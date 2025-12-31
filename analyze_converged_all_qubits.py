from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import matplotlib.pyplot as plt


# -----------------------------
# Parsing helpers
# -----------------------------

def _to_int(x: Optional[str]) -> Optional[int]:
    if x is None:
        return None
    try:
        return int(float(x))
    except Exception:
        return None

def _to_float(x: Optional[str]) -> Optional[float]:
    if x is None:
        return None
    try:
        return float(x)
    except Exception:
        return None

def _get_kv(lines: List[str], key: str) -> Optional[str]:
    prefix = key + ","
    for ln in lines:
        if ln.startswith(prefix):
            return ln.split(",", 1)[1].strip()
    return None

def parse_losses(lines: List[str]) -> List[Tuple[int, float]]:
    """
    Find the 'Iteration,Loss' block and parse numeric rows.
    """
    out: List[Tuple[int, float]] = []
    for i, ln in enumerate(lines):
        if ln.strip() == "Iteration,Loss":
            for row in lines[i + 1 :]:
                row = row.strip()
                if not row or "," not in row:
                    break
                a, b = row.split(",", 1)
                it = _to_int(a.strip())
                ls = _to_float(b.strip())
                if it is None or ls is None:
                    break
                out.append((it, ls))
            break
    return out

def parse_ansatz_tree_stats(raw_text: str) -> Dict[str, Optional[int]]:
    """
    Extract:
      - ansatz_steps: number of quoted circuits in 'Ansatz Tree'
        implemented as count of 'q_0:' occurrences after 'Ansatz Tree'
      - approx_gate_columns_max: rough proxy for circuit width by max count of '┤' in q_0 lines
    """
    stats: Dict[str, Optional[int]] = {
        "ansatz_steps": None,
        "approx_gate_columns_max": None,
    }

    pos = raw_text.find("Ansatz Tree")
    if pos < 0:
        return stats

    tail = raw_text[pos:]

    # Each circuit includes lines like: q_0: ┤ I ├┤ X ├ ...
    steps = tail.count("q_0:")
    stats["ansatz_steps"] = steps if steps > 0 else None

    # width proxy: count occurrences of '┤' on q_0 lines
    max_cols = 0
    for ln in tail.splitlines():
        if "q_0:" in ln:
            cols = ln.count("┤")
            max_cols = max(max_cols, cols)
    stats["approx_gate_columns_max"] = max_cols if max_cols > 0 else None

    return stats

def parse_converged_file(path: Path, loss_threshold: float = 1e-8) -> Dict:
    raw = path.read_text(errors="ignore")
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]

    # Be robust to occasional key naming differences
    job_id = _get_kv(lines, "job_id")

    n_qubits = _get_kv(lines, "n_qubits")
    term_count = _get_kv(lines, "term_count")

    cond = _get_kv(lines, "condition_number")
    if cond is None:
        # fallback if any file uses slightly different key
        cond = _get_kv(lines, "condition_number")

    losses = parse_losses(lines)
    iters = [i for i, _ in losses]
    lvals = [v for _, v in losses]

    n_iterations = len(losses) if losses else None
    final_loss = lvals[-1] if lvals else None
    min_loss = min(lvals) if lvals else None

    converged_iter_by_loss = None
    if losses:
        for i, v in losses:
            if v <= loss_threshold:
                converged_iter_by_loss = i
                break

    ans = parse_ansatz_tree_stats(raw)

    rec = {
        "file": path.name,
        "path": str(path),
        "job_id": _to_int(job_id),
        "n_qubits": _to_int(n_qubits),
        "term_count": _to_int(term_count),
        "condition_number": _to_float(cond),
        "n_iterations": n_iterations,
        "final_loss": final_loss,
        "min_loss": min_loss,
        "converged_iter_by_loss": converged_iter_by_loss,
        # What you asked for ("from ansatz tree structure")
        "ansatz_steps": ans.get("ansatz_steps"),
        "converged_step_from_ansatz": ans.get("ansatz_steps"),
        # extra useful proxy for complexity
        "approx_gate_columns_max": ans.get("approx_gate_columns_max"),
    }
    return rec


# -----------------------------
# Plotting helpers
# -----------------------------

def ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)

def plot_hist(series: pd.Series, title: str, xlabel: str, outpath: Path, bins: int = 30) -> None:
    s = series.dropna()
    if len(s) == 0:
        return
    plt.figure()
    plt.hist(s, bins=bins)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()

def plot_scatter(x: pd.Series, y: pd.Series, title: str, xlabel: str, ylabel: str, outpath: Path, ylog: bool = False) -> None:
    df = pd.DataFrame({"x": x, "y": y}).dropna()
    if len(df) == 0:
        return
    plt.figure()
    plt.scatter(df["x"], df["y"], s=18)
    if ylog:
        plt.yscale("log")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()

def plot_box_by_termcount(df: pd.DataFrame, value_col: str, title: str, outpath: Path) -> None:
    """
    Box plot of a metric vs term_count categories (if multiple term_count values exist).
    """
    if "term_count" not in df.columns or value_col not in df.columns:
        return
    d = df[["term_count", value_col]].dropna()
    if d.empty:
        return
    groups = []
    labels = []
    for tc, sub in d.groupby("term_count"):
        groups.append(sub[value_col].values)
        labels.append(str(int(tc)))
    if len(groups) < 2:
        return
    plt.figure()
    plt.boxplot(groups, labels=labels, showfliers=False)
    plt.title(title)
    plt.xlabel("term_count")
    plt.ylabel(value_col)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()

def plot_termcount_vs_condition_scatter(df, title, outpath):
    d = df[["term_count", "condition_number"]].dropna()
    if d.empty:
        return
    plt.figure()
    plt.scatter(d["term_count"], d["condition_number"], s=25)
    plt.yscale("log")
    plt.xlabel("term_count")
    plt.ylabel("condition_number (log scale)")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()


def plot_termcount_vs_condition_box(df, title, outpath):
    d = df[["term_count", "condition_number"]].dropna()
    if d.empty:
        return
    groups = []
    labels = []
    for tc, sub in sorted(d.groupby("term_count")):
        if len(sub) > 0:
            groups.append(sub["condition_number"].values)
            labels.append(str(int(tc)))
    if len(groups) < 2:
        return
    plt.figure()
    plt.boxplot(groups, labels=labels, showfliers=False)
    plt.yscale("log")
    plt.xlabel("term_count")
    plt.ylabel("condition_number (log scale)")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()


def plot_termcount_vs_condition_median(df, title, outpath):
    d = df[["term_count", "condition_number"]].dropna()
    if d.empty:
        return
    med = d.groupby("term_count")["condition_number"].median()
    if len(med) < 2:
        return
    plt.figure()
    plt.plot(med.index, med.values, marker="o")
    plt.yscale("log")
    plt.xlabel("term_count")
    plt.ylabel("median condition_number (log scale)")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(outpath, dpi=200)
    plt.close()



# -----------------------------
# Main
# -----------------------------

def main():
    root = Path(".").resolve()

    cqs_dirs = sorted([p for p in root.iterdir()
                       if p.is_dir() and p.name.startswith("CQS_") and p.name.endswith("_qubit")])

    if not cqs_dirs:
        print(f"No CQS_*_qubit folders found under: {root}")
        return

    out_summ = root / "summaries"
    out_plots = root / "plots"
    ensure_dir(out_summ)
    ensure_dir(out_plots)

    all_rows: List[Dict] = []

    # Infer n_qubits from folder name if missing
    folder_q_re = re.compile(r"CQS_(\d+)_qubit$")

    for cqs in cqs_dirs:
        conv = cqs / "converged_lin_sys"
        if not conv.exists():
            print(f"[SKIP] {cqs.name}: missing converged_lin_sys/")
            continue

        files = sorted(conv.glob("*.csv"))
        if not files:
            print(f"[SKIP] {cqs.name}: no csv files in converged_lin_sys/")
            continue

        folder_q = None
        m = folder_q_re.search(cqs.name)
        if m:
            folder_q = int(m.group(1))

        rows = []
        for f in files:
            try:
                rec = parse_converged_file(f, loss_threshold=1e-8)
                if rec["n_qubits"] is None:
                    rec["n_qubits"] = folder_q
                rec["cqs_folder"] = cqs.name
                rows.append(rec)
            except Exception as e:
                print(f"[WARN] {cqs.name}: failed parsing {f.name}: {e}")

        if not rows:
            print(f"[SKIP] {cqs.name}: nothing parsable")
            continue

        df = pd.DataFrame(rows)

        # Write per-qubit summary
        q = folder_q if folder_q is not None else df["n_qubits"].dropna().iloc[0]
        df.to_csv(out_summ / f"converged_summary_{int(q)}q.csv", index=False)
        print(f"[OK] {cqs.name}: wrote summaries/converged_summary_{int(q)}q.csv ({len(df)} rows)")

        all_rows.extend(rows)

        # Make plots
        qplot = out_plots / f"{int(q)}q"
        ensure_dir(qplot)

        plot_hist(df["condition_number"], f"{int(q)} qubits: condition_number", "condition_number", qplot / "hist_condition_number.png")
        plot_hist(df["term_count"], f"{int(q)} qubits: term_count", "term_count", qplot / "hist_term_count.png")
        plot_hist(df["ansatz_steps"], f"{int(q)} qubits: ansatz_steps", "ansatz_steps", qplot / "hist_ansatz_steps.png")
        plot_hist(df["n_iterations"], f"{int(q)} qubits: n_iterations", "n_iterations", qplot / "hist_n_iterations.png")

        plot_scatter(df["condition_number"], df["ansatz_steps"],
                     f"{int(q)} qubits: ansatz_steps vs condition_number",
                     "condition_number", "ansatz_steps",
                     qplot / "scatter_cond_vs_ansatz_steps.png")

        plot_scatter(df["condition_number"], df["final_loss"],
                     f"{int(q)} qubits: final_loss vs condition_number",
                     "condition_number", "final_loss (log)",
                     qplot / "scatter_cond_vs_final_loss_log.png",
                     ylog=True)

        plot_scatter(df["condition_number"], df["converged_iter_by_loss"],
                     f"{int(q)} qubits: converged_iter_by_loss vs condition_number",
                     "condition_number", "converged_iter_by_loss",
                     qplot / "scatter_cond_vs_converged_iter.png")

        # Extra meaningful grouping plot (if term_count varies)
        plot_box_by_termcount(df, "ansatz_steps",
                              f"{int(q)} qubits: ansatz_steps by term_count",
                              qplot / "box_ansatz_steps_by_term_count.png")

        plot_box_by_termcount(df, "condition_number",
                              f"{int(q)} qubits: condition_number by term_count",
                              qplot / "box_condition_number_by_term_count.png")
        
        plot_termcount_vs_condition_scatter(
                                df,
                                f"{int(q)} qubits: condition_number vs term_count",
                                qplot / "scatter_term_count_vs_condition_number_log.png"
                            )

        plot_termcount_vs_condition_box(df,
                                f"{int(q)} qubits: condition_number by term_count",
                                qplot / "box_condition_number_by_term_count.png")

        plot_termcount_vs_condition_median(df,
                                f"{int(q)} qubits: median condition_number vs term_count",
                                qplot / "median_condition_number_vs_term_count.png")


    # Combined summary across all qubits
    if all_rows:
        all_df = pd.DataFrame(all_rows)
        all_df.to_csv(out_summ / "converged_summary_all.csv", index=False)
        print(f"\n[OK] wrote summaries/converged_summary_all.csv ({len(all_df)} rows)")
        print(f"[OK] plots are under plots/<n>q/")

if __name__ == "__main__":
    main()
