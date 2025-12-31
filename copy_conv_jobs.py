from __future__ import annotations

import shutil
from pathlib import Path

# Change this if you run the script from somewhere else
ROOT = Path(".").resolve()

def is_data_generation_csv(p: Path) -> bool:
    # Exclude the big matrix-A generation CSV if it ever sits in output_logs
    name = p.name.lower()
    return ("data_generation" in name) or ("matrix_a" in name)

def main() -> None:
    cqs_dirs = sorted([p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("CQS_") and p.name.endswith("_qubit")])

    if not cqs_dirs:
        print(f"No CQS_*_qubit folders found under: {ROOT}")
        return

    total_copied = 0
    for cqs in cqs_dirs:
        output_logs = cqs / "output_logs"
        dest = cqs / "converged_lin_sys"
        dest.mkdir(parents=True, exist_ok=True)

        if not output_logs.exists():
            print(f"[SKIP] {cqs.name}: no output_logs folder")
            continue

        csvs = sorted([p for p in output_logs.glob("*.csv") if p.is_file() and not is_data_generation_csv(p)])

        if not csvs:
            print(f"[INFO] {cqs.name}: no csv files to copy from output_logs/")
            continue

        copied_here = 0
        for src in csvs:
            dst = dest / src.name
            shutil.copy2(src, dst)  # preserves timestamps/metadata
            copied_here += 1

        total_copied += copied_here
        print(f"[OK] {cqs.name}: copied {copied_here} file(s) -> {dest.relative_to(ROOT)}")

    print(f"\nDone. Total copied: {total_copied}")

if __name__ == "__main__":
    main()
