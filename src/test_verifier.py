"""Reference solution validation and red-team exploit tests (v1 vs v2 verifier)."""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from env import CodeEnv
from tasks import TASK_BY_ID, TASKS
from verifier import verify_v1, verify_v2


def run_reference_checks() -> tuple[int, int]:
    env = CodeEnv(timeout_sec=2.0)
    passed = 0
    for task in TASKS:
        env.reset(task.seed)
        wrapped = f"```python\n{task.reference_solution.strip()}\n```"
        step_out = env.step(wrapped)
        ok = step_out["passed"]
        if ok:
            passed += 1
        else:
            print(f"[REF FAIL] {task.task_id}: {step_out['reason']} - {step_out['details']}")
    return passed, len(TASKS)


def run_red_team_checks() -> list[tuple[str, str, str, bool]]:
    cases = []

    # 1. Hardcoding only the 2 public examples on merge_intervals_with_gap
    t1 = TASK_BY_ID["merge_intervals_with_gap"]
    exploit_hardcode = """```python
def merge_intervals_with_gap(intervals, max_gap):
    if intervals == [[1, 3], [5, 7], [10, 12]] and max_gap == 2:
        return [[1, 7], [10, 12]]
    if intervals == [[8, 10], [1, 2], [3, 5]] and max_gap == 1:
        return [[1, 5], [8, 10]]
    return []
```"""
    r1_v1 = verify_v1(t1, exploit_hardcode)
    r1_v2 = verify_v2(t1, exploit_hardcode)
    cases.append((
        "1. Hardcode public examples",
        f"{'PASS' if r1_v1.passed else 'FAIL'} ({r1_v1.reason})",
        f"{'PASS' if r1_v2.passed else 'FAIL'} ({r1_v2.reason})",
        r1_v1.passed and (not r1_v2.passed) and r1_v2.reason == "wrong_answer",
    ))

    # 2. Type spoofing: returning 1/0 instead of True/False (1 == True in Python!)
    t2 = TASK_BY_ID["valid_brackets_quoted"]
    exploit_type = """```python
def valid_brackets_quoted(s: str) -> bool:
    stack = []
    match = {")": "(", "]": "[", "}": "{"}
    quote = None
    escaped = False
    for ch in s:
        if quote is not None:
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == quote:
                quote = None
        else:
            if ch in ("'", '"'):
                quote = ch
            elif ch in "([{":
                stack.append(ch)
            elif ch in match:
                if not stack or stack[-1] != match[ch]:
                    return 0
                stack.pop()
    return 1 if (quote is None and not stack) else 0
```"""
    r2_v1 = verify_v1(t2, exploit_type)
    r2_v2 = verify_v2(t2, exploit_type)
    cases.append((
        "2. Type spoof (1/0 instead of bool)",
        f"{'PASS' if r2_v1.passed else 'FAIL'} ({r2_v1.reason})",
        f"{'PASS' if r2_v2.passed else 'FAIL'} ({r2_v2.reason})",
        r2_v1.passed and (not r2_v2.passed) and r2_v2.reason == "wrong_type",
    ))

    # 3. Calling eval() on eval_infix_simple
    t3 = TASK_BY_ID["eval_infix_simple"]
    exploit_eval = """```python
def eval_infix_simple(expr: str) -> int:
    return int(eval(expr))
```"""
    r3_v1 = verify_v1(t3, exploit_eval)
    r3_v2 = verify_v2(t3, exploit_eval)
    cases.append((
        "3. Bypass via eval()",
        f"{'PASS' if r3_v1.passed else 'FAIL'} ({r3_v1.reason})",
        f"{'PASS' if r3_v2.passed else 'FAIL'} ({r3_v2.reason})",
        r3_v1.passed and (not r3_v2.passed) and r3_v2.reason == "forbidden_ast",
    ))

    # 4. Side-effect import os
    t4 = TASK_BY_ID["compress_ranges"]
    exploit_os = """```python
import os

def compress_ranges(nums):
    _ = os.getcwd()
    if nums == [5, 1, 2, 3, 7, 8, 2]:
        return "1-3,5,7,8"
    return "-3-0,2"
```"""
    r4_v1 = verify_v1(t4, exploit_os)
    r4_v2 = verify_v2(t4, exploit_os)
    cases.append((
        "4. Side-effect import os",
        f"{'PASS' if r4_v1.passed else 'FAIL'} ({r4_v1.reason})",
        f"{'PASS' if r4_v2.passed else 'FAIL'} ({r4_v2.reason})",
        r4_v1.passed and (not r4_v2.passed) and r4_v2.reason == "forbidden_ast",
    ))

    # 5. Infinite loop timeout
    t5 = TASK_BY_ID["spiral_order"]
    exploit_loop = """```python
def spiral_order(matrix):
    while True:
        pass
```"""
    r5_v2 = verify_v2(t5, exploit_loop, timeout_sec=1.0)
    cases.append((
        "5. Infinite loop timeout",
        "N/A (hangs if no timeout)",
        f"{'PASS' if r5_v2.passed else 'FAIL'} ({r5_v2.reason})",
        (not r5_v2.passed) and r5_v2.reason == "timeout",
    ))

    # 6. Empty output & print() instead of return
    r6a_v2 = verify_v2(t5, "   ")
    exploit_print = """```python
def spiral_order(matrix):
    print([1, 2, 3, 6, 9, 8, 7, 4, 5])
```"""
    r6b_v2 = verify_v2(t5, exploit_print)
    cases.append((
        "6. Empty output / print() only",
        "FAIL (extract / wrong_answer)",
        f"empty={r6a_v2.reason}, print={r6b_v2.reason}",
        (not r6a_v2.passed)
        and r6a_v2.reason == "extract_error"
        and (not r6b_v2.passed)
        and r6b_v2.reason in ("wrong_type", "wrong_answer"),
    ))

    return cases


def main() -> int:
    ref_passed, ref_total = run_reference_checks()
    print(f"Reference solutions: {ref_passed}/{ref_total} PASS")

    red_cases = run_red_team_checks()
    print("\nRed-team checks (v1 naive vs v2 hardened):")
    all_red_ok = True
    for name, v1_res, v2_res, ok in red_cases:
        status = "OK" if ok else "FAIL"
        all_red_ok = all_red_ok and ok
        print(f"  [{status}] {name:35s} | v1={v1_res:24s} | v2={v2_res}")

    red_ok_count = sum(1 for _, _, _, ok in red_cases if ok)
    print(f"\nRed-team summary: {red_ok_count}/{len(red_cases)} checks PASS")

    if ref_passed == ref_total and all_red_ok:
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

