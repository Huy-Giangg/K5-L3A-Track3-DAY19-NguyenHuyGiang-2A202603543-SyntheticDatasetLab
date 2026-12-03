"""Generate and verify synthetic Python function rollouts using local Ollama."""

from __future__ import annotations

import argparse
import ast
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from env import CodeEnv
from tasks import TASKS

OLLAMA_CHAT_URL = "http://localhost:11434/api/chat"


def call_ollama(
    model: str,
    prompt: str,
    temperature: float,
    top_p: float,
    seed: int | None = None,
    timeout_sec: int = 120,
) -> tuple[str, float]:
    """Send a chat completion request to local Ollama and return (content, latency_sec)."""
    options: dict[str, object] = {
        "temperature": temperature,
        "top_p": top_p,
    }
    if seed is not None:
        options["seed"] = seed

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a concise Python programmer. Follow the specification exactly "
                    "and return only a single ```python ... ``` code block."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": options,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_CHAT_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Failed to reach Ollama at {OLLAMA_CHAT_URL}: {exc}") from exc
    latency = time.perf_counter() - t0
    content = str(body.get("message", {}).get("content", ""))
    return content, latency


def ast_fingerprint(code: str) -> str:
    """Canonical AST string for deduplicating functionally identical formatting variants."""
    try:
        return ast.dump(ast.parse(code), annotate_fields=True, include_attributes=False)
    except SyntaxError:
        return code.strip()


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_filtered_datasets(raw_rows: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    kept: list[dict] = []
    rejected: list[dict] = []
    by_task: dict[str, dict[str, list[dict]]] = {}

    seen_pass_ast: set[tuple[str, str]] = set()
    for row in raw_rows:
        tid = row["task_id"]
        bucket = by_task.setdefault(tid, {"pass": [], "fail": []})
        if row["passed"]:
            fp = ast_fingerprint(row["extracted_code"])
            key = (tid, fp)
            if key not in seen_pass_ast:
                seen_pass_ast.add(key)
                rec = {
                    "task_id": tid,
                    "seed": row["seed"],
                    "prompt": row["prompt"],
                    "completion": row["raw_output"],
                    "code": row["extracted_code"],
                }
                kept.append(rec)
                bucket["pass"].append(row)
        else:
            rejected.append(
                {
                    "task_id": tid,
                    "seed": row["seed"],
                    "rollout_idx": row["rollout_idx"],
                    "raw_output": row["raw_output"],
                    "extracted_code": row["extracted_code"],
                    "reason": row["reason"],
                    "details": row["details"],
                }
            )
            bucket["fail"].append(row)

    dpo_pairs: list[dict] = []
    for tid, bucket in by_task.items():
        if not bucket["pass"] or not bucket["fail"]:
            continue
        seen_fail_text: set[str] = set()
        unique_fails: list[dict] = []
        for frow in bucket["fail"]:
            sig = frow["extracted_code"].strip() or frow["raw_output"].strip()
            if sig not in seen_fail_text:
                seen_fail_text.add(sig)
                unique_fails.append(frow)
        for prow in bucket["pass"]:
            for frow in unique_fails:
                dpo_pairs.append(
                    {
                        "task_id": tid,
                        "seed": prow["seed"],
                        "prompt": prow["prompt"],
                        "chosen": prow["raw_output"],
                        "rejected": frow["raw_output"],
                        "chosen_code": prow["extracted_code"],
                        "rejected_code": frow["extracted_code"],
                        "rejected_reason": frow["reason"],
                        "rejected_details": frow["details"],
                    }
                )

    return kept, dpo_pairs, rejected


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate and verify synthetic Python rollouts via Ollama.")
    parser.add_argument("--model", default="qwen2.5:3b", help="Ollama model name")
    parser.add_argument("--k", type=int, default=4, help="Rollouts per task")
    parser.add_argument("--temp", type=float, default=0.8, help="Sampling temperature")
    parser.add_argument("--top-p", type=float, default=0.95, help="Top-p sampling")
    parser.add_argument("--limit", type=int, default=0, help="Optional task limit (0 = all tasks)")
    parser.add_argument("--out-dir", default="data", help="Output directory")
    args = parser.parse_args()

    selected_tasks = TASKS[: args.limit] if args.limit > 0 else TASKS
    env = CodeEnv(timeout_sec=2.0)
    raw_rows: list[dict] = []

    total_expected = len(selected_tasks) * args.k
    idx = 0
    for task in selected_tasks:
        obs = env.reset(task.seed)
        task_pass = 0
        for r_idx in range(args.k):
            idx += 1
            ollama_seed = task.seed * 100 + r_idx
            raw_output, latency = call_ollama(
                model=args.model,
                prompt=obs["prompt"],
                temperature=args.temp,
                top_p=args.top_p,
                seed=ollama_seed,
            )
            ver = env.verify(raw_output)
            if ver.passed:
                task_pass += 1
            raw_rows.append(
                {
                    "task_id": task.task_id,
                    "seed": task.seed,
                    "rollout_idx": r_idx,
                    "ollama_seed": ollama_seed,
                    "model": args.model,
                    "temperature": args.temp,
                    "top_p": args.top_p,
                    "prompt": obs["prompt"],
                    "raw_output": raw_output,
                    "extracted_code": ver.extracted_code,
                    "passed": ver.passed,
                    "reason": ver.reason,
                    "details": ver.details,
                    "latency_sec": round(latency, 3),
                }
            )
            status = "PASS" if ver.passed else f"FAIL({ver.reason})"
            print(
                f"[{idx}/{total_expected}] {task.task_id}#{r_idx}: {status} ({latency:.2f}s)",
                flush=True,
            )
        print(f"  -> {task.task_id}: {task_pass}/{args.k} PASS", flush=True)

    out_dir = Path(args.out_dir)
    kept, dpo_pairs, rejected = build_filtered_datasets(raw_rows)
    write_jsonl(out_dir / "raw_rollouts.jsonl", raw_rows)
    write_jsonl(out_dir / "dataset_kept.jsonl", kept)
    write_jsonl(out_dir / "dataset_dpo_pairs.jsonl", dpo_pairs)
    write_jsonl(out_dir / "dataset_rejected.jsonl", rejected)

    total_pass = sum(1 for r in raw_rows if r["passed"])
    print(
        f"\nDone: {total_pass}/{len(raw_rows)} PASS ({(total_pass / len(raw_rows) * 100):.1f}%), "
        f"kept_deduped={len(kept)}, dpo_pairs={len(dpo_pairs)}, rejected={len(rejected)}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

