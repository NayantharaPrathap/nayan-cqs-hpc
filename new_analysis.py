from __future__ import annotations

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


# -----------------------
# Helpers
# -----------------------

def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def scatter(df, x, y, title, xlabel, ylabel, out, ylog=False):
    d = df[[x, y]].dropna()
    if d.empty:
        return
    plt.figure()
    plt.scatter(d[x], d[y], s=25)
    if ylog:
        plt.yscale("log")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close()


def boxplot(df, x, y, title, xlabel, ylabel, out, ylog=False):
    d = df[[x, y]].dropna()
    if d.empty:
        return

    groups = []
    labels = []
    for val, sub in sorted(d.groupby(x)):
        if len(sub) > 0:
            groups.append(sub[y].values)
            labels.append(str(int(val)))

    if len(groups) < 2:
        return

    plt.figure()
    plt.boxplot(groups, labels=labels, showfliers=False)
    if ylog:
        plt.yscale("log")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(out, dpi=200)
    plt.close()


# -----------------------
# Main
# -----------------------

def main():
    root = Path(".").resolve()
    summ_dir = root / "summaries"
    plot_dir = root / "plots"

    ensure_dir(plot_dir)

    summary_files = sorted(summ_dir.glob("converged_summary_*q.csv"))
    if not summary_files:
        print("No converged_summary_*q.csv files found.")
        return

    avg_term_records = []

    for sf in summary_files:
        df = pd.read_csv(sf)
        if "n_qubits" not in df.columns:
            continue

        q = int(df["n_qubits"].dropna().iloc[0])
        qplot = plot_dir / f"{q}q"
        ensure_dir(qplot)

        # ---- condition_number vs term_count ----
        scatter(
            df,
            "term_count",
            "condition_number",
            f"{q} qubits: condition_number vs term_count",
            "term_count",
            "condition_number (log)",
            qplot / "scatter_term_count_vs_condition_number.png",
            ylog=True,
        )

        boxplot(
            df,
            "term_count",
            "condition_number",
            f"{q} qubits: condition_number by term_count",
            "term_count",
            "condition_number (log)",
            qplot / "box_condition_number_by_term_count.png",
            ylog=True,
        )

        # ---- ansatz_steps vs term_count ----
        scatter(
            df,
            "term_count",
            "ansatz_steps",
            f"{q} qubits: ansatz_steps vs term_count",
            "term_count",
            "ansatz_steps",
            qplot / "scatter_term_count_vs_ansatz_steps.png",
        )

        boxplot(
            df,
            "term_count",
            "ansatz_steps",
            f"{q} qubits: ansatz_steps by term_count",
            "term_count",
            "ansatz_steps",
            qplot / "box_ansatz_steps_by_term_count.png",
        )

        # ---- converged_iter_by_loss vs term_count ----
        if "converged_iter_by_loss" in df.columns:
            scatter(
                df,
                "term_count",
                "converged_iter_by_loss",
                f"{q} qubits: converged_iter vs term_count",
                "term_count",
                "converged_iter_by_loss",
                qplot / "scatter_term_count_vs_converged_iter.png",
            )

            boxplot(
                df,
                "term_count",
                "converged_iter_by_loss",
                f"{q} qubits: converged_iter by term_count",
                "term_count",
                "converged_iter_by_loss",
                qplot / "box_converged_iter_by_term_count.png",
            )

        # ---- avg term_count for this qubit ----
        if "term_count" in df.columns:
            avg_tc = df["term_count"].dropna().mean()
            avg_term_records.append({"n_qubits": q, "avg_term_count": avg_tc})

        print(f"[OK] Plots generated for {q} qubits")

    # ---- global plot: avg term_count vs qubits ----
    if avg_term_records:
        gdf = pd.DataFrame(avg_term_records).sort_values("n_qubits")

        plt.figure()
        plt.plot(gdf["n_qubits"], gdf["avg_term_count"], marker="o")
        plt.xlabel("n_qubits")
        plt.ylabel("average term_count (converged)")
        plt.title("Average term count vs qubit number")

        # FORCE integer ticks on x-axis
        plt.yticks(gdf["n_qubits"].astype(int))
        plt.xticks(gdf["n_qubits"].astype(int))

        plt.tight_layout()
        plt.savefig(plot_dir / "avg_term_count_vs_qubits.png", dpi=200)
        plt.close()
        print("[OK] Global plot: avg_term_count_vs_qubits.png")

    


if __name__ == "__main__":
    main()
