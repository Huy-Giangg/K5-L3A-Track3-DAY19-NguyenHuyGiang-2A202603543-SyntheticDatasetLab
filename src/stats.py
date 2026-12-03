"""Compute and optionally re-verify dataset statistics for LAB 19."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tasks import TASK_BY_ID
from verifier import verify_v2


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Print and re-verify dataset statistics.")
    parser.add_argument("--data-dir", default="data", help="Directory containing jsonl outputs")
    parser.add_argument(
        "--reverify",
        action="store_true",
        help="Re-run verify_v2 on every raw rollout and verify stored counts match 100%",
    )
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    raw = read_jsonl(data_dir / "raw_rollouts.jsonl")
    kept = read_jsonl(data_dir / "dataset_kept.jsonl")
    dpo = read_jsonl(data_dir / "dataset_dpo_pairs.jsonl")
    rejected = read_jsonl(data_dir / "dataset_rejected.jsonl")

    if not raw:
        print(f"No raw rollouts found in {data_dir / 'raw_rollouts.jsonl'}")
        return 1

    if args.reverify:
        mismatches = 0
        for row in raw:
            task = TASK_BY_ID[row["task_id"]]
            res = verify_v2(task, row["raw_output"])
            if res.passed != row["passed"] or res.reason != row["reason"]:
                mismatches += 1
                print(
                    f"[MISMATCH] {row['task_id']}#{row['rollout_idx']}: "
                    f"stored=({row['passed']}, {row['reason']}) vs fresh=({res.passed}, {res.reason})"
                )
        pct = (len(raw) - mismatches) / len(raw) * 100
        print(f"Re-verification: {len(raw) - mismatches}/{len(raw)} ({pct:.1f}%) match stored results.")
        if mismatches > 0:
            return 1

    by_task: dict[str, list[dict]] = defaultdict(list)
    for row in raw:
        by_task[row["task_id"]].append(row)

    total_tasks = len(by_task)
    total_rollouts = len(raw)
    pass_count = sum(1 for r in raw if r["passed"])
    fail_count = total_rollouts - pass_count
    pass_rate = pass_count / total_rollouts if total_rollouts else 0.0

    all_pass_tasks = 0
    mixed_tasks = 0
    all_fail_tasks = 0
    for tid, rows in by_task.items():
        p = sum(1 for r in rows if r["passed"])
        if p == len(rows):
            all_pass_tasks += 1
        elif p == 0:
            all_fail_tasks += 1
        else:
            mixed_tasks += 1

    reason_counts = Counter(r["reason"] for r in raw if not r["passed"])
    avg_latency = sum(r.get("latency_sec", 0.0) for r in raw) / total_rollouts

    models = sorted({r["model"] for r in raw})
    temps = sorted({r["temperature"] for r in raw})
    k_vals = sorted({len(rows) for rows in by_task.values()})

    print("\n=== LAB 19 Dataset Statistics ===")
    print(f"Model(s): {', '.join(models)} | Temperature(s): {temps} | k/task: {k_vals}")
    print(f"Total tasks: {total_tasks}")
    print(f"Total rollouts: {total_rollouts} (avg latency: {avg_latency:.2f}s/rollout)")
    print(f"Raw PASS: {pass_count}/{total_rollouts} ({pass_rate * 100:.2f}%)")
    print(f"Raw FAIL: {fail_count}/{total_rollouts} ({(1 - pass_rate) * 100:.2f}%)")
    print(f"Kept (PASS after per-task AST dedupe): {len(kept)}")
    print(f"DPO preference pairs (chosen vs unique rejected): {len(dpo)}")
    print(f"Rejected file rows: {len(rejected)}")
    print("\nTask-level breakdown:")
    print(f"  All-PASS tasks : {all_pass_tasks}/{total_tasks}")
    print(f"  Mixed (PASS+FAIL): {mixed_tasks}/{total_tasks}")
    print(f"  All-FAIL tasks : {all_fail_tasks}/{total_tasks}")

    print("\nPer-task pass counts:")
    for tid in [t for t in TASK_BY_ID if t in by_task]:
        rows = by_task[tid]
        p = sum(1 for r in rows if r["passed"])
        print(f"  {tid:28s}: {p}/{len(rows)} PASS")

    print("\nRejection reasons:")
    for reason, cnt in reason_counts.most_common():
        print(f"  {reason:20s}: {cnt}")

    print("\nSample rejected rollouts (up to 5):")
    for r in rejected[:5]:
        print(f"  - {r['task_id']}#{r['rollout_idx']} [{r['reason']}]: {r['details']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

