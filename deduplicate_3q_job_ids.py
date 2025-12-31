from __future__ import annotations

import re
from pathlib import Path
from collections import defaultdict

JOB_RE = re.compile(r"job_(\d+)_nq_3\.csv")

def parse_csv(path: Path):
    """
    Extract condition_number and full loss trajectory.
    """
    condition_number = None
    losses = []

    with path.open() as f:
        lines = [l.strip() for l in f if l.strip()]

    # parse header
    for i, line in enumerate(lines):
        if line.startswith("condition_number"):
            condition_number = float(line.split(",")[1])
        if line == "Iteration,Loss":
            # parse losses
            for row in lines[i+1:]:
                if "," not in row:
                    break
                _, loss = row.split(",")
                losses.append(float(loss))
            break

    if condition_number is None or not losses:
        raise ValueError(f"Could not parse {path.name}")

    return condition_number, tuple(losses)

def main():
    root = Path(".").resolve()

    files = list(root.glob("*job_*_nq_3.csv"))
    if not files:
        print("No 3-qubit job files found.")
        return

    # group by job_id
    groups = defaultdict(list)
    for f in files:
        m = JOB_RE.search(f.name)
        if m:
            groups[int(m.group(1))].append(f)

    # determine next available job_id
    all_job_ids = set(groups.keys())
    next_job_id = max(all_job_ids) + 1

    for job_id, paths in sorted(groups.items()):
        if len(paths) == 1:
            continue  # no duplication

        print(f"\nJob ID {job_id}: {len(paths)} files")

        signatures = {}
        for p in paths:
            sig = parse_csv(p)
            signatures.setdefault(sig, []).append(p)

        # if all identical, do nothing
        if len(signatures) == 1:
            print("  All files identical → no action")
            continue

        # otherwise rename extras
        print("  DIFFERENT content detected → renaming needed")

        # keep the first signature as canonical
        canonical_sig = list(signatures.keys())[0]

        for sig, sig_paths in signatures.items():
            if sig == canonical_sig:
                continue

            for p in sig_paths:
                new_name = p.name.replace(
                    f"job_{job_id}_nq_3",
                    f"job_{next_job_id}_nq_3"
                )
                new_path = p.with_name(new_name)

                print(f"  RENAME: {p.name} → {new_name}")
                p.rename(new_path)
                next_job_id += 1

    print("\nDone.")

if __name__ == "__main__":
    main()
