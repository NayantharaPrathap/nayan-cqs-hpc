from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def main():
    root = Path(".").resolve()
    summ_dir = root / "summaries"
    plot_dir = root / "plots"
    plot_dir.mkdir(exist_ok=True)

    records = []

    # Read all per-qubit summary files
    for sf in sorted(summ_dir.glob("converged_summary_*q.csv")):
        df = pd.read_csv(sf)

        if "n_qubits" not in df.columns:
            continue
        if "ansatz_steps" not in df.columns:
            print(f"[SKIP] {sf.name}: no ansatz_steps column")
            continue

        # one qubit number per file
        q = int(df["n_qubits"].dropna().iloc[0])

        # average depth over converged jobs
        avg_depth = df["ansatz_steps"].dropna().mean()

        records.append({
            "n_qubits": q,
            "avg_depth": avg_depth
        })

    if not records:
        print("No data found for avg depth vs qubits.")
        return

    gdf = pd.DataFrame(records).sort_values("n_qubits")

    # ---- plot ----
    plt.figure()
    plt.plot(gdf["n_qubits"], gdf["avg_depth"], marker="o")
    plt.xlabel("n_qubits")
    plt.ylabel("average ansatz depth (converged jobs)")
    plt.title("Average ansatz depth vs qubit number")

    # force integer ticks on x-axis
    plt.xticks(gdf["n_qubits"].astype(int))

    plt.tight_layout()
    plt.savefig(plot_dir / "avg_depth_vs_qubits.png", dpi=200)
    plt.close()

    print("[OK] Wrote plots/avg_depth_vs_qubits.png")


if __name__ == "__main__":
    main()
