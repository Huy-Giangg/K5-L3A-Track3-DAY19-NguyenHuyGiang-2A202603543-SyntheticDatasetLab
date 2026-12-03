"""Task definitions, public/hidden tests, and reference solutions for LAB 19."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Task:
    task_id: str
    seed: int
    func_name: str
    signature: str
    prompt: str
    public_tests: list[tuple[tuple[Any, ...], Any]]
    hidden_tests: list[tuple[tuple[Any, ...], Any]]
    reference_solution: str


def _wrap_prompt(spec: str, signature: str, examples: str) -> str:
    return (
        f"Write a Python function `{signature}`.\n\n"
        f"Specification:\n{spec}\n\n"
        f"Examples:\n{examples}\n\n"
        "Requirements:\n"
        "- Use Python 3 standard library only (no third-party libraries, no os/sys/eval/exec/open).\n"
        "- Do not mutate input arguments.\n"
        "- Return ONLY a single ```python ... ``` code block containing the complete function."
    )


TASKS: list[Task] = [
    Task(
        task_id="merge_intervals_with_gap",
        seed=0,
        func_name="merge_intervals_with_gap",
        signature="def merge_intervals_with_gap(intervals: list[list[int]], max_gap: int) -> list[list[int]]:",
        prompt=_wrap_prompt(
            "Given a list of closed integer intervals `[start, end]` (with `start <= end`) and a non-negative integer `max_gap`, "
            "sort the intervals and merge any two intervals `[a, b]` and `[c, d]` (where `a <= c`) if `c - b <= max_gap`. "
            "Return the merged intervals as a sorted list of `[start, end]` lists. Return `[]` for empty input.",
            "def merge_intervals_with_gap(intervals: list[list[int]], max_gap: int) -> list[list[int]]:",
            "- merge_intervals_with_gap([[1, 3], [5, 7], [10, 12]], 2) -> [[1, 7], [10, 12]]\n"
            "- merge_intervals_with_gap([[8, 10], [1, 2], [3, 5]], 1) -> [[1, 5], [8, 10]]",
        ),
        public_tests=[
            (([[1, 3], [5, 7], [10, 12]], 2), [[1, 7], [10, 12]]),
            (([[8, 10], [1, 2], [3, 5]], 1), [[1, 5], [8, 10]]),
        ],
        hidden_tests=[
            (([], 3), []),
            (([[5, 5]], 0), [[5, 5]]),
            (([[1, 4], [2, 3]], 0), [[1, 4]]),
            (([[-10, -5], [-4, 0], [3, 4]], 1), [[-10, 0], [3, 4]]),
            (([[1, 2], [3, 4], [5, 6]], 0), [[1, 2], [3, 4], [5, 6]]),
            (([[1, 2], [3, 4], [5, 6]], 1), [[1, 6]]),
        ],
        reference_solution="""def merge_intervals_with_gap(intervals: list[list[int]], max_gap: int) -> list[list[int]]:
    if not intervals:
        return []
    sorted_iv = sorted([iv[0], iv[1]] for iv in intervals)
    merged = [sorted_iv[0]]
    for start, end in sorted_iv[1:]:
        if start - merged[-1][1] <= max_gap:
            if end > merged[-1][1]:
                merged[-1][1] = end
        else:
            merged.append([start, end])
    return merged
""",
    ),
    Task(
        task_id="decode_rle",
        seed=1,
        func_name="decode_rle",
        signature="def decode_rle(s: str) -> str | None:",
        prompt=_wrap_prompt(
            "Decode a run-length encoded string `s` where each run consists of a positive integer count (>= 1) "
            "followed by a single character. If a character is preceded by a backslash `\\`, it is treated as a literal character "
            "(so `3\\2` decodes to `'222'` and `2\\\\` decodes to `'\\\\'`). "
            "Return `None` if `s` is malformed: count must be >= 1 (e.g. `0a` is invalid), "
            "every character must have a count before it, a trailing count with no character is invalid, and a trailing single `\\` is invalid. "
            "Empty string `\"\"` decodes to `\"\"`.",
            "def decode_rle(s: str) -> str | None:",
            "- decode_rle(\"12a2b\") -> \"aaaaaaaaaaaabb\"\n"
            "- decode_rle(\"3\\\\21\\\\\\\\\") -> \"222\\\\\"",
        ),
        public_tests=[
            (("12a2b",), "aaaaaaaaaaaabb"),
            (("3\\21\\\\",), "222\\"),
        ],
        hidden_tests=[
            (("",), ""),
            (("0a",), None),
            (("abc",), None),
            (("3",), None),
            (("2\\",), None),
            (("1\\a2\\0",), "a00"),
            (("10x1y",), "xxxxxxxxxxy"),
        ],
        reference_solution="""def decode_rle(s: str) -> str | None:
    if s == "":
        return ""
    out: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        if not s[i].isdigit():
            return None
        j = i
        while j < n and s[j].isdigit():
            j += 1
        count = int(s[i:j])
        if count <= 0 or j >= n:
            return None
        if s[j] == "\\\\":
            if j + 1 >= n:
                return None
            ch = s[j + 1]
            i = j + 2
        else:
            ch = s[j]
            i = j + 1
        out.append(ch * count)
    return "".join(out)
""",
    ),
    Task(
        task_id="evaluate_rpn",
        seed=2,
        func_name="evaluate_rpn",
        signature="def evaluate_rpn(tokens: list[str]) -> int | None:",
        prompt=_wrap_prompt(
            "Evaluate an integer Reverse Polish Notation (RPN) expression given as `tokens`. "
            "Supported operators are `+`, `-`, `*`, `/`, `^` (power). "
            "Integer division `/` must truncate toward zero (e.g. `-7 / 2 == -3`). "
            "Return `None` if `tokens` is empty, contains an invalid token, has insufficient operands, "
            "leaves more or fewer than 1 value on the stack at the end, divides by zero, or raises to a negative exponent.",
            "def evaluate_rpn(tokens: list[str]) -> int | None:",
            "- evaluate_rpn([\"2\", \"1\", \"+\", \"3\", \"*\"]) -> 9\n"
            "- evaluate_rpn([\"-7\", \"2\", \"/\"]) -> -3",
        ),
        public_tests=[
            ((["2", "1", "+", "3", "*"],), 9),
            ((["-7", "2", "/"],), -3),
        ],
        hidden_tests=[
            (([],), None),
            ((["4", "0", "/"],), None),
            ((["2", "-1", "^"],), None),
            ((["2", "3", "^", "1", "-"],), 7),
            ((["1", "2"],), None),
            ((["+"],), None),
            ((["5", "1", "2", "+", "4", "*", "+", "3", "-"],), 14),
            ((["3", "abc", "+"],), None),
        ],
        reference_solution="""def evaluate_rpn(tokens: list[str]) -> int | None:
    if not tokens:
        return None
    stack: list[int] = []
    ops = {"+", "-", "*", "/", "^"}
    for tok in tokens:
        if tok in ops:
            if len(stack) < 2:
                return None
            b = stack.pop()
            a = stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            elif tok == "/":
                if b == 0:
                    return None
                stack.append(int(a / b))
            else:
                if b < 0:
                    return None
                stack.append(a ** b)
        else:
            try:
                if tok.startswith("+") and len(tok) > 1 and tok[1:].isdigit():
                    val = int(tok)
                elif tok.startswith("-") and len(tok) > 1 and tok[1:].isdigit():
                    val = int(tok)
                elif tok.isdigit():
                    val = int(tok)
                else:
                    return None
            except ValueError:
                return None
            stack.append(val)
    if len(stack) != 1:
        return None
    return stack[0]
""",
    ),
    Task(
        task_id="parse_semver_sort",
        seed=3,
        func_name="parse_semver_sort",
        signature="def parse_semver_sort(versions: list[str]) -> list[str]:",
        prompt=_wrap_prompt(
            "Sort a list of SemVer 2.0.0 version strings in ascending precedence order. "
            "Format: `MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]`. "
            "Rules: compare `MAJOR`, `MINOR`, `PATCH` numerically. A normal release has higher precedence than a prerelease (e.g. `1.0.0-alpha < 1.0.0`). "
            "Prerelease identifiers separated by `.` are compared left-to-right: numeric identifiers (digits only) compare numerically, "
            "alphanumeric identifiers compare lexicographically (ASCII), numeric < alphanumeric, and a shorter prerelease list < longer if all preceding match. "
            "`+BUILD` metadata is ignored for precedence (preserve original strings in output; break exact precedence ties stably).",
            "def parse_semver_sort(versions: list[str]) -> list[str]:",
            "- parse_semver_sort([\"1.0.0\", \"1.0.0-alpha\", \"1.0.0-1\"]) -> [\"1.0.0-1\", \"1.0.0-alpha\", \"1.0.0\"]\n"
            "- parse_semver_sort([\"1.0.0-alpha.1\", \"1.0.0-alpha\", \"1.0.0-alpha.beta\"]) -> [\"1.0.0-alpha\", \"1.0.0-alpha.1\", \"1.0.0-alpha.beta\"]",
        ),
        public_tests=[
            ((["1.0.0", "1.0.0-alpha", "1.0.0-1"],), ["1.0.0-1", "1.0.0-alpha", "1.0.0"]),
            ((["1.0.0-alpha.1", "1.0.0-alpha", "1.0.0-alpha.beta"],), ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta"]),
        ],
        hidden_tests=[
            (([],), []),
            ((["1.10.0", "1.2.0", "1.0.0"],), ["1.0.0", "1.2.0", "1.10.0"]),
            ((["1.0.0-2", "1.0.0-10", "1.0.0-1"],), ["1.0.0-1", "1.0.0-2", "1.0.0-10"]),
            ((["1.0.0+build1", "1.0.0+build2", "1.0.0-rc.1+99"],), ["1.0.0-rc.1+99", "1.0.0+build1", "1.0.0+build2"]),
            ((["2.0.0", "1.9.9-z", "1.9.9"],), ["1.9.9-z", "1.9.9", "2.0.0"]),
            ((["1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-beta.a"],), ["1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-beta.a"]),
        ],
        reference_solution="""from functools import cmp_to_key


def parse_semver_sort(versions: list[str]) -> list[str]:
    def parse(v: str):
        no_build = v.split("+", 1)[0]
        if "-" in no_build:
            core, pre = no_build.split("-", 1)
            pre_parts = pre.split(".")
        else:
            core = no_build
            pre_parts = []
        major, minor, patch = (int(x) for x in core.split("."))
        return (major, minor, patch, pre_parts)

    def cmp_ver(a: str, b: str) -> int:
        ma, mia, pa, prea = parse(a)
        mb, mib, pb, preb = parse(b)
        if (ma, mia, pa) != (mb, mib, pb):
            return -1 if (ma, mia, pa) < (mb, mib, pb) else 1
        if not prea and not preb:
            return 0
        if not prea:
            return 1
        if not preb:
            return -1
        for x, y in zip(prea, preb):
            if x == y:
                continue
            x_num = x.isdigit()
            y_num = y.isdigit()
            if x_num and y_num:
                return -1 if int(x) < int(y) else 1
            if x_num != y_num:
                return -1 if x_num else 1
            return -1 if x < y else 1
        if len(prea) != len(preb):
            return -1 if len(prea) < len(preb) else 1
        return 0

    return sorted(versions, key=cmp_to_key(cmp_ver))
""",
    ),
    Task(
        task_id="shortest_path_grid",
        seed=4,
        func_name="shortest_path_grid",
        signature="def shortest_path_grid(grid: list[list[int]], start: list[int], end: list[int]) -> int:",
        prompt=_wrap_prompt(
            "Given a 2D binary `grid` where `0` is open and `1` is a wall, `start = [r1, c1]`, and `end = [r2, c2]`, "
            "find the minimum number of 4-directional steps to move from `start` to `end` if you are allowed to break **at most 1 wall**. "
            "Assume `start` and `end` are within bounds (`start` may or may not be `0`, `end` may be `0` or `1`, breaking a wall on `start` or `end` counts toward the 1-wall budget if that cell is `1`). "
            "Return `-1` if unreachable.",
            "def shortest_path_grid(grid: list[list[int]], start: list[int], end: list[int]) -> int:",
            "- shortest_path_grid([[0, 1, 0], [0, 1, 0], [0, 0, 0]], [0, 0], [0, 2]) -> 2\n"
            "- shortest_path_grid([[0, 1], [1, 1]], [0, 0], [1, 1]) -> -1",
        ),
        public_tests=[
            (([[0, 1, 0], [0, 1, 0], [0, 0, 0]], [0, 0], [0, 2]), 2),
            (([[0, 1], [1, 1]], [0, 0], [1, 1]), -1),
        ],
        hidden_tests=[
            (([[0]], [0, 0], [0, 0]), 0),
            (([[1]], [0, 0], [0, 0]), 0),
            (([[0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0]], [0, 0], [0, 3]), 7),
            (([[0, 1, 0], [1, 1, 1], [0, 1, 0]], [0, 0], [2, 2]), -1),
            (([[0, 0, 0], [1, 1, 0], [0, 0, 0], [0, 1, 1], [0, 0, 0]], [0, 0], [4, 2]), 6),
        ],
        reference_solution="""from collections import deque


def shortest_path_grid(grid: list[list[int]], start: list[int], end: list[int]) -> int:
    if not grid or not grid[0]:
        return -1
    rows, cols = len(grid), len(grid[0])
    sr, sc = start
    er, ec = end
    start_broken = grid[sr][sc]
    if start_broken > 1:
        return -1
    if (sr, sc) == (er, ec):
        return 0
    best_broken = [[-1] * cols for _ in range(rows)]
    best_broken[sr][sc] = start_broken
    q = deque([(sr, sc, start_broken, 0)])
    while q:
        r, c, broken, dist = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                nb = broken + grid[nr][nc]
                if nb <= 1 and (best_broken[nr][nc] == -1 or nb < best_broken[nr][nc]):
                    if (nr, nc) == (er, ec):
                        return dist + 1
                    best_broken[nr][nc] = nb
                    q.append((nr, nc, nb, dist + 1))
    return -1
""",
    ),
    Task(
        task_id="schedule_max_weight",
        seed=5,
        func_name="schedule_max_weight",
        signature="def schedule_max_weight(jobs: list[list[int]]) -> int:",
        prompt=_wrap_prompt(
            "Given a list of jobs `[start, end, weight]` (`start < end`, `weight >= 0`), "
            "select a subset of non-overlapping jobs that maximizes total weight. "
            "Two jobs `[s1, e1, w1]` and `[s2, e2, w2]` do NOT overlap if `e1 <= s2` or `e2 <= s1` (touching endpoints are allowed). "
            "Return the maximum total weight (0 if `jobs` is empty).",
            "def schedule_max_weight(jobs: list[list[int]]) -> int:",
            "- schedule_max_weight([[1, 3, 5], [2, 5, 6], [4, 6, 5]]) -> 10\n"
            "- schedule_max_weight([[1, 2, 10], [2, 3, 20]]) -> 30",
        ),
        public_tests=[
            (([[1, 3, 5], [2, 5, 6], [4, 6, 5]],), 10),
            (([[1, 2, 10], [2, 3, 20]],), 30),
        ],
        hidden_tests=[
            (([],), 0),
            (([[1, 4, 10]],), 10),
            (([[1, 3, 20], [2, 5, 20], [3, 10, 100], [6, 9, 70]],), 120),
            (([[1, 2, 50], [3, 5, 20], [6, 19, 100], [2, 100, 200]],), 250),
            (([[1, 5, 10], [1, 5, 25], [1, 5, 15]],), 25),
        ],
        reference_solution="""from bisect import bisect_right


def schedule_max_weight(jobs: list[list[int]]) -> int:
    if not jobs:
        return 0
    sorted_jobs = sorted(jobs, key=lambda j: j[1])
    ends = [j[1] for j in sorted_jobs]
    n = len(sorted_jobs)
    dp = [0] * (n + 1)
    for i, (start, _, weight) in enumerate(sorted_jobs, start=1):
        prev_idx = bisect_right(ends, start, 0, i - 1)
        dp[i] = max(dp[i - 1], dp[prev_idx] + weight)
    return dp[n]
""",
    ),
    Task(
        task_id="normalize_vn_phone",
        seed=6,
        func_name="normalize_vn_phone",
        signature="def normalize_vn_phone(raw: str) -> str | None:",
        prompt=_wrap_prompt(
            "Normalize a Vietnamese mobile phone number string `raw` into standard 10-digit format `'0XXXXXXXXX'`. "
            "Allow spaces, hyphens `-`, dots `.`, and parentheses `(` `)` as separators (e.g. `(+84) 912-345.678`). "
            "Reject if any letter or other invalid character appears, or if `+` appears anywhere except the very start (after optional leading spaces). "
            "Valid prefixes after stripping separators: `0` followed by 9 digits, or `+84` followed by 9 digits, or `84` followed by 9 digits. "
            "After normalizing to `0` + 9 digits, the second digit (carrier prefix) must be one of `'3'`, `'5'`, `'7'`, `'8'`, `'9'`. "
            "Return `None` if invalid.",
            "def normalize_vn_phone(raw: str) -> str | None:",
            "- normalize_vn_phone(\"(+84) 912-345.678\") -> \"0912345678\"\n"
            "- normalize_vn_phone(\"84 24 1234 5678\") -> None",
        ),
        public_tests=[
            (("(+84) 912-345.678",), "0912345678"),
            (("84 24 1234 5678",), None),
        ],
        hidden_tests=[
            (("0381234567",), "0381234567"),
            (("84701234567",), "0701234567"),
            (("055-123-4567",), "0551234567"),
            (("089.123.4567",), "0891234567"),
            (("+84 0912345678",), None),
            (("091234567",), None),
            (("09123456789",), None),
            (("0912a45678",), None),
            (("09+12345678",), None),
        ],
        reference_solution="""def normalize_vn_phone(raw: str) -> str | None:
    if not isinstance(raw, str):
        return None
    allowed_sep = set(" -().")
    cleaned: list[str] = []
    has_plus = False
    for ch in raw:
        if ch.isdigit():
            cleaned.append(ch)
        elif ch == "+":
            if has_plus or cleaned:
                return None
            has_plus = True
        elif ch in allowed_sep:
            continue
        else:
            return None
    digits = "".join(cleaned)
    if has_plus:
        if not digits.startswith("84") or len(digits) != 11:
            return None
        norm = "0" + digits[2:]
    elif digits.startswith("84"):
        if len(digits) != 11:
            return None
        norm = "0" + digits[2:]
    elif digits.startswith("0"):
        if len(digits) != 10:
            return None
        norm = digits
    else:
        return None
    if norm[1] not in {"3", "5", "7", "8", "9"}:
        return None
    return norm
""",
    ),
    Task(
        task_id="flatten_json_keys",
        seed=7,
        func_name="flatten_json_keys",
        signature="def flatten_json_keys(obj: dict, sep: str = \".\") -> dict:",
        prompt=_wrap_prompt(
            "Flatten a nested JSON-like dictionary `obj` into a flat dictionary using `sep` between path segments. "
            "Both nested `dict`s and `list`s must be traversed (list indices become string segments `'0'`, `'1'`, ...). "
            "If a nested `dict` is empty `{}` or a `list` is empty `[]` (not the top-level empty `{}`), keep it as a leaf value at its path. "
            "If the top-level `obj` is `{}`, return `{}`.",
            "def flatten_json_keys(obj: dict, sep: str = \".\") -> dict:",
            "- flatten_json_keys({\"a\": {\"b\": [10, 20]}, \"c\": {}}) -> {\"a.b.0\": 10, \"a.b.1\": 20, \"c\": {}}\n"
            "- flatten_json_keys({}, \"/\") -> {}",
        ),
        public_tests=[
            (({"a": {"b": [10, 20]}, "c": {}},), {"a.b.0": 10, "a.b.1": 20, "c": {}}),
            (({}, "/"), {}),
        ],
        hidden_tests=[
            (({"x": [{"y": True}, []], "z": None}, "_"), {"x_0_y": True, "x_1": [], "z": None}),
            (({"a": {"b": {"c": 1}}},), {"a.b.c": 1}),
            (({"empty": []},), {"empty": []}),
            (({"list": [[1, 2], [3]]},), {"list.0.0": 1, "list.0.1": 2, "list.1.0": 3}),
        ],
        reference_solution="""def flatten_json_keys(obj: dict, sep: str = ".") -> dict:
    if not obj:
        return {}
    out: dict = {}

    def walk(val, prefix: str) -> None:
        if isinstance(val, dict):
            if not val:
                out[prefix] = {}
                return
            for k, v in val.items():
                key = f"{prefix}{sep}{k}" if prefix else str(k)
                walk(v, key)
        elif isinstance(val, list):
            if not val:
                out[prefix] = []
                return
            for idx, item in enumerate(val):
                key = f"{prefix}{sep}{idx}" if prefix else str(idx)
                walk(item, key)
        else:
            out[prefix] = val

    walk(obj, "")
    return out
""",
    ),
    Task(
        task_id="split_csv_line",
        seed=8,
        func_name="split_csv_line",
        signature="def split_csv_line(line: str) -> list[str]:",
        prompt=_wrap_prompt(
            "Parse a single CSV line into a list of field strings without using the `csv` module. "
            "Rules: fields are separated by `,`. A field may be enclosed in double quotes `\"...\"`; inside quotes, commas are literal "
            "and `\"\"` represents a single literal `\"`. For unquoted fields, strip leading and trailing spaces; "
            "for quoted fields, preserve spaces inside the quotes (and ignore spaces immediately outside the closing/opening quotes). "
            "Empty string `\"\"` returns `[\"\"]`. Trailing comma like `\"a,\"` returns `[\"a\", \"\"]`.",
            "def split_csv_line(line: str) -> list[str]:",
            "- split_csv_line(' 1 , \"hello, world\" , \"say \"\"hi\"\"\" ') -> ['1', 'hello, world', 'say \"hi\"']\n"
            "- split_csv_line('a,,b') -> ['a', '', 'b']",
        ),
        public_tests=[
            ((' 1 , "hello, world" , "say ""hi""" ',), ["1", "hello, world", 'say "hi"']),
            (("a,,b",), ["a", "", "b"]),
        ],
        hidden_tests=[
            (("",), [""]),
            (("a,",), ["a", ""]),
            ((",",), ["", ""]),
            (('"  spaced  ", plain ',), ["  spaced  ", "plain"]),
            (('""""',), ['"']),
            (('  "x,y"  , z',), ["x,y", "z"]),
        ],
        reference_solution="""def split_csv_line(line: str) -> list[str]:
    fields: list[str] = []
    cur: list[str] = []
    in_quotes = False
    was_quoted = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    cur.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                cur.append(ch)
        else:
            if ch == '"' and not "".join(cur).strip():
                cur.clear()
                in_quotes = True
                was_quoted = True
            elif ch == ",":
                val = "".join(cur)
                fields.append(val if was_quoted else val.strip())
                cur.clear()
                was_quoted = False
            else:
                if not was_quoted:
                    cur.append(ch)
        i += 1
    val = "".join(cur)
    fields.append(val if was_quoted else val.strip())
    return fields
""",
    ),
    Task(
        task_id="top_k_frequent",
        seed=9,
        func_name="top_k_frequent",
        signature="def top_k_frequent(text: str, k: int) -> list[str]:",
        prompt=_wrap_prompt(
            "Extract alphanumeric words (`[A-Za-z0-9]+`, ignoring punctuation and splitting on non-alphanumeric characters) from `text`, "
            "lowercase them, count frequencies, and return the top `k` most frequent words. "
            "Break frequency ties by alphabetical order (ascending). If `k <= 0` or no words exist, return `[]`.",
            "def top_k_frequent(text: str, k: int) -> list[str]:",
            "- top_k_frequent(\"Apple, banana! apple; Orange? banana.\", 2) -> [\"apple\", \"banana\"]\n"
            "- top_k_frequent(\"b a c b a\", 2) -> [\"a\", \"b\"]",
        ),
        public_tests=[
            (("Apple, banana! apple; Orange? banana.", 2), ["apple", "banana"]),
            (("b a c b a", 2), ["a", "b"]),
        ],
        hidden_tests=[
            (("", 3), []),
            (("hello world", 0), []),
            (("hello world", -1), []),
            (("one-two one_two one", 2), ["one", "two"]),
            (("x1 x2 x1 x3", 5), ["x1", "x2", "x3"]),
            (("Z z a A b B", 3), ["a", "b", "z"]),
        ],
        reference_solution="""import re
from collections import Counter


def top_k_frequent(text: str, k: int) -> list[str]:
    if k <= 0 or not text:
        return []
    words = re.findall(r"[A-Za-z0-9]+", text.lower())
    counts = Counter(words)
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [word for word, _ in ranked[:k]]
""",
    ),
    Task(
        task_id="valid_brackets_quoted",
        seed=10,
        func_name="valid_brackets_quoted",
        signature="def valid_brackets_quoted(s: str) -> bool:",
        prompt=_wrap_prompt(
            "Check whether brackets `()`, `[]`, `{}` in string `s` are balanced and properly nested, "
            "**ignoring any brackets that appear inside single-quoted `'...'` or double-quoted `\"...\"` string literals**. "
            "Inside a quoted literal, a backslash `\\` escapes the next character (so `\\\"` or `\\'` does not close the quote, and `\\\\` is an escaped backslash). "
            "If a quote is left unclosed at the end of `s`, return `False`. Ignore all other characters.",
            "def valid_brackets_quoted(s: str) -> bool:",
            "- valid_brackets_quoted('([\"(\"] )') -> True\n"
            "- valid_brackets_quoted('(\"abc') -> False",
        ),
        public_tests=[
            (('(["("] )',), True),
            (('("abc',), False),
        ],
        hidden_tests=[
            (("",), True),
            (('"([{"',), True),
            (('("\\\\")',), True),
            (('("\\")',), False),
            (("([)]",), False),
            (("{'a': [1, 2], 'b': '(]'}",), True),
            (("(()",), False),
            (("[]}",), False),
        ],
        reference_solution="""def valid_brackets_quoted(s: str) -> bool:
    stack: list[str] = []
    match = {")": "(", "]": "[", "}": "{"}
    opens = set(match.values())
    quote: str | None = None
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
            elif ch in opens:
                stack.append(ch)
            elif ch in match:
                if not stack or stack[-1] != match[ch]:
                    return False
                stack.pop()
    return quote is None and not stack
""",
    ),
    Task(
        task_id="roman_to_int_strict",
        seed=11,
        func_name="roman_to_int_strict",
        signature="def roman_to_int_strict(s: str) -> int | None:",
        prompt=_wrap_prompt(
            "Convert a **strictly canonical** uppercase Roman numeral string `s` (representing an integer in `1..3999`) to an integer. "
            "Return `None` if `s` is empty, contains lowercase or invalid characters, uses non-canonical forms "
            "(such as `IIII`, `VV`, `IC`, `IM`, `IIV`, `VX`, `XXC`), or is out of range.",
            "def roman_to_int_strict(s: str) -> int | None:",
            "- roman_to_int_strict(\"MCMXCIV\") -> 1994\n"
            "- roman_to_int_strict(\"IIII\") -> None",
        ),
        public_tests=[
            (("MCMXCIV",), 1994),
            (("IIII",), None),
        ],
        hidden_tests=[
            (("",), None),
            (("ic",), None),
            (("IC",), None),
            (("VV",), None),
            (("IIV",), None),
            (("MMMM",), None),
            (("MMMCMXCIX",), 3999),
            (("XLII",), 42),
            (("CDXLIV",), 444),
        ],
        reference_solution="""def roman_to_int_strict(s: str) -> int | None:
    if not isinstance(s, str) or not s:
        return None
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch not in values:
            return None
        if i + 1 < len(s) and s[i + 1] in values and values[ch] < values[s[i + 1]]:
            total += values[s[i + 1]] - values[ch]
            i += 2
        else:
            total += values[ch]
            i += 1
    if not (1 <= total <= 3999):
        return None
    table = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    ]
    rem = total
    canonical: list[str] = []
    for num, sym in table:
        while rem >= num:
            canonical.append(sym)
            rem -= num
    if "".join(canonical) != s:
        return None
    return total
""",
    ),
    Task(
        task_id="spiral_order",
        seed=12,
        func_name="spiral_order",
        signature="def spiral_order(matrix: list[list[int]]) -> list[int]:",
        prompt=_wrap_prompt(
            "Given an `m x n` 2D matrix of integers, return all elements in clockwise spiral order starting from the top-left corner. "
            "Handle empty matrices (`[]` or `[[]]`), 1-row, 1-column, and non-square matrices.",
            "def spiral_order(matrix: list[list[int]]) -> list[int]:",
            "- spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]) -> [1, 2, 3, 6, 9, 8, 7, 4, 5]\n"
            "- spiral_order([[1, 2, 3, 4]]) -> [1, 2, 3, 4]",
        ),
        public_tests=[
            (([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), [1, 2, 3, 6, 9, 8, 7, 4, 5]),
            (([[1, 2, 3, 4]],), [1, 2, 3, 4]),
        ],
        hidden_tests=[
            (([],), []),
            (([[]],), []),
            (([[1], [2], [3]],), [1, 2, 3]),
            (([[1, 2], [3, 4], [5, 6]],), [1, 2, 4, 6, 5, 3]),
            (([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]],), [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]),
        ],
        reference_solution="""def spiral_order(matrix: list[list[int]]) -> list[int]:
    if not matrix or not matrix[0]:
        return []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    res: list[int] = []
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            res.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            res.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                res.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                res.append(matrix[r][left])
            left += 1
    return res
""",
    ),
    Task(
        task_id="lru_cache_ops",
        seed=13,
        func_name="lru_cache_ops",
        signature="def lru_cache_ops(capacity: int, ops: list[list]) -> list[int]:",
        prompt=_wrap_prompt(
            "Simulate an LRU Cache with integer `capacity >= 0` on a sequence of operations `ops`. "
            "Each op is either `[\"put\", key, value]` or `[\"get\", key]`. "
            "`get(key)` returns the value if present (and marks it most recently used), else `-1`. "
            "`put(key, value)` inserts or updates `key` (marking it most recently used) and evicts the least recently used key if capacity is exceeded. "
            "If `capacity == 0`, `put` stores nothing and every `get` returns `-1`. Return the list of results from all `get` operations.",
            "def lru_cache_ops(capacity: int, ops: list[list]) -> list[int]:",
            "- lru_cache_ops(2, [[\"put\", 1, 1], [\"put\", 2, 2], [\"get\", 1], [\"put\", 3, 3], [\"get\", 2]]) -> [1, -1]\n"
            "- lru_cache_ops(0, [[\"put\", 1, 1], [\"get\", 1]]) -> [-1]",
        ),
        public_tests=[
            ((2, [["put", 1, 1], ["put", 2, 2], ["get", 1], ["put", 3, 3], ["get", 2]]), [1, -1]),
            ((0, [["put", 1, 1], ["get", 1]]), [-1]),
        ],
        hidden_tests=[
            ((2, []), []),
            ((1, [["put", 1, 10], ["put", 1, 20], ["get", 1], ["put", 2, 30], ["get", 1], ["get", 2]]), [20, -1, 30]),
            ((2, [["put", 1, 1], ["put", 2, 2], ["put", 1, 10], ["put", 3, 3], ["get", 2], ["get", 1]]), [-1, 10]),
            ((2, [["get", 5], ["put", 5, 5], ["get", 5]]), [-1, 5]),
        ],
        reference_solution="""from collections import OrderedDict


def lru_cache_ops(capacity: int, ops: list[list]) -> list[int]:
    cache: OrderedDict[int, int] = OrderedDict()
    results: list[int] = []
    for op in ops:
        if op[0] == "get":
            key = op[1]
            if key in cache:
                cache.move_to_end(key)
                results.append(cache[key])
            else:
                results.append(-1)
        elif op[0] == "put":
            if capacity <= 0:
                continue
            key, val = op[1], op[2]
            if key in cache:
                cache[key] = val
                cache.move_to_end(key)
            else:
                if len(cache) >= capacity:
                    cache.popitem(last=False)
                cache[key] = val
    return results
""",
    ),
    Task(
        task_id="min_coins_limited",
        seed=14,
        func_name="min_coins_limited",
        signature="def min_coins_limited(coins: list[int], amount: int) -> int:",
        prompt=_wrap_prompt(
            "Given a list `coins` where each element may be used **at most once** (0/1 bounded coin change), "
            "and a non-negative integer `amount`, return the minimum number of coins needed to sum to `amount`, or `-1` if impossible. "
            "If `amount == 0`, return `0`.",
            "def min_coins_limited(coins: list[int], amount: int) -> int:",
            "- min_coins_limited([1, 2, 5, 5], 11) -> 3\n"
            "- min_coins_limited([2, 4], 5) -> -1",
        ),
        public_tests=[
            (([1, 2, 5, 5], 11), 3),
            (([2, 4], 5), -1),
        ],
        hidden_tests=[
            (([], 0), 0),
            (([1, 2], 0), 0),
            (([], 3), -1),
            (([1, 3, 4], 6), -1),
            (([1, 3, 4, 5], 7), 2),
            (([2, 2, 2, 5], 6), 3),
            (([10, 5, 2, 1], 16), 3),
        ],
        reference_solution="""def min_coins_limited(coins: list[int], amount: int) -> int:
    if amount == 0:
        return 0
    if amount < 0:
        return -1
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for c in coins:
        if c <= 0 or c > amount:
            continue
        for s in range(amount, c - 1, -1):
            if dp[s - c] + 1 < dp[s]:
                dp[s] = dp[s - c] + 1
    return -1 if dp[amount] > amount else dp[amount]
""",
    ),
    Task(
        task_id="group_anagrams_sorted",
        seed=15,
        func_name="group_anagrams_sorted",
        signature="def group_anagrams_sorted(words: list[str]) -> list[list[str]]:",
        prompt=_wrap_prompt(
            "Group `words` into anagram groups **case-insensitively** (keeping original strings, including duplicates if any). "
            "Sort each group's strings in ascending lexicographical order (`sorted(group)`). "
            "Sort the list of groups by descending group size, breaking ties by the first word in each group ascending (`(-len(g), g[0])`).",
            "def group_anagrams_sorted(words: list[str]) -> list[list[str]]:",
            "- group_anagrams_sorted([\"Eat\", \"tea\", \"tan\", \"ate\", \"nat\", \"bat\"]) -> [[\"Eat\", \"ate\", \"tea\"], [\"nat\", \"tan\"], [\"bat\"]]\n"
            "- group_anagrams_sorted([]) -> []",
        ),
        public_tests=[
            ((["Eat", "tea", "tan", "ate", "nat", "bat"],), [["Eat", "ate", "tea"], ["nat", "tan"], ["bat"]]),
            (([],), []),
        ],
        hidden_tests=[
            ((["a"],), [["a"]]),
            ((["ab", "ba", "ab"],), [["ab", "ab", "ba"]]),
            ((["Z", "a", "B"],), [["B"], ["Z"], ["a"]]),
            ((["listen", "silent", "enlist", "rat", "tar", "art"],), [["art", "rat", "tar"], ["enlist", "listen", "silent"]]),
        ],
        reference_solution="""from collections import defaultdict


def group_anagrams_sorted(words: list[str]) -> list[list[str]]:
    if not words:
        return []
    groups: dict[str, list[str]] = defaultdict(list)
    for w in words:
        key = "".join(sorted(w.lower()))
        groups[key].append(w)
    res = [sorted(g) for g in groups.values()]
    res.sort(key=lambda g: (-len(g), g[0]))
    return res
""",
    ),
    Task(
        task_id="compress_ranges",
        seed=16,
        func_name="compress_ranges",
        signature="def compress_ranges(nums: list[int]) -> str:",
        prompt=_wrap_prompt(
            "Given a list of integers `nums`, deduplicate and sort them in ascending order, then format consecutive integer runs: "
            "a run of length `>= 3` (e.g. `1, 2, 3, 4`) becomes `'1-4'`, while runs of length 1 or 2 stay individual comma-separated numbers "
            "(e.g. `6, 7` stays `'6,7'`). Join all parts with `','` (no spaces). Return `''` if `nums` is empty.",
            "def compress_ranges(nums: list[int]) -> str:",
            "- compress_ranges([5, 1, 2, 3, 7, 8, 2]) -> \"1-3,5,7,8\"\n"
            "- compress_ranges([-3, -2, -1, 0, 2]) -> \"-3-0,2\"",
        ),
        public_tests=[
            (([5, 1, 2, 3, 7, 8, 2],), "1-3,5,7,8"),
            (([-3, -2, -1, 0, 2],), "-3-0,2"),
        ],
        hidden_tests=[
            (([],), ""),
            (([42],), "42"),
            (([1, 2],), "1,2"),
            (([1, 2, 3],), "1-3"),
            (([-5, -4, -3, -1, 0, 1, 2],), "-5--3,-1-2"),
            (([10, 10, 11, 12, 14, 15],), "10-12,14,15"),
        ],
        reference_solution="""def compress_ranges(nums: list[int]) -> str:
    if not nums:
        return ""
    uniq = sorted(set(nums))
    parts: list[str] = []
    start = prev = uniq[0]
    for x in uniq[1:]:
        if x == prev + 1:
            prev = x
        else:
            if prev - start >= 2:
                parts.append(f"{start}-{prev}")
            elif prev == start + 1:
                parts.append(str(start))
                parts.append(str(prev))
            else:
                parts.append(str(start))
            start = prev = x
    if prev - start >= 2:
        parts.append(f"{start}-{prev}")
    elif prev == start + 1:
        parts.append(str(start))
        parts.append(str(prev))
    else:
        parts.append(str(start))
    return ",".join(parts)
""",
    ),
    Task(
        task_id="eval_infix_simple",
        seed=17,
        func_name="eval_infix_simple",
        signature="def eval_infix_simple(expr: str) -> int:",
        prompt=_wrap_prompt(
            "Evaluate a valid integer arithmetic infix expression `expr` containing non-negative integers, spaces, parentheses `( )`, "
            "binary `+`, `-`, `*`, and unary `+` / `-` (e.g. `\"-2 * (3 + -4)\"`). "
            "Standard precedence applies (`*` before binary `+` and `-`, unary binds tighter than `*` or inside expressions like `-(2+3)`). "
            "Do NOT use `eval`, `exec`, or `ast.literal_eval`.",
            "def eval_infix_simple(expr: str) -> int:",
            "- eval_infix_simple(\"2 + 3 * (4 - 1)\") -> 11\n"
            "- eval_infix_simple(\"-2 * (3 + -4)\") -> 2",
        ),
        public_tests=[
            (("2 + 3 * (4 - 1)",), 11),
            (("-2 * (3 + -4)",), 2),
        ],
        hidden_tests=[
            (("42",), 42),
            (("-(2 + 3) * 4",), -20),
            (("--5 + +3",), 8),
            (("1 - 2 - 3",), -4),
            (("((1 + 2) * (3 - 5))",), -6),
            (("10 - 2 * 3 + 4 * (1 - 2)",), 0),
        ],
        reference_solution="""def eval_infix_simple(expr: str) -> int:
    tokens: list[str] = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit():
            j = i
            while j < n and expr[j].isdigit():
                j += 1
            tokens.append(expr[i:j])
            i = j
        else:
            tokens.append(ch)
            i += 1

    pos = 0

    def parse_expr() -> int:
        nonlocal pos
        val = parse_term()
        while pos < len(tokens) and tokens[pos] in ("+", "-"):
            op = tokens[pos]
            pos += 1
            rhs = parse_term()
            val = val + rhs if op == "+" else val - rhs
        return val

    def parse_term() -> int:
        nonlocal pos
        val = parse_factor()
        while pos < len(tokens) and tokens[pos] == "*":
            pos += 1
            val *= parse_factor()
        return val

    def parse_factor() -> int:
        nonlocal pos
        tok = tokens[pos]
        if tok == "+":
            pos += 1
            return parse_factor()
        if tok == "-":
            pos += 1
            return -parse_factor()
        if tok == "(":
            pos += 1
            val = parse_expr()
            pos += 1
            return val
        pos += 1
        return int(tok)

    return parse_expr()
""",
    ),
    Task(
        task_id="cron_next_minutes",
        seed=18,
        func_name="cron_next_minutes",
        signature="def cron_next_minutes(expr: str, start_min: int, count: int) -> list[int] | None:",
        prompt=_wrap_prompt(
            "Parse a cron minute-field expression `expr` (valid minute values are `0..59`) and return the next `count` matching minute values "
            "strictly after `start_min` (i.e. checking `start_min + 1, start_min + 2, ...` wrapping modulo 60). "
            "Supported comma-separated sub-expressions: `*`, `*/step`, `num`, `a-b`, `a-b/step` (where `0 <= a <= b <= 59` and `step >= 1`). "
            "Return `None` if `expr` is invalid, `count < 0`, or `start_min` is not in `0..59`. If `count == 0`, return `[]`.",
            "def cron_next_minutes(expr: str, start_min: int, count: int) -> list[int] | None:",
            "- cron_next_minutes(\"*/15\", 14, 4) -> [15, 30, 45, 0]\n"
            "- cron_next_minutes(\"5,10-14/2\", 5, 3) -> [10, 12, 14]",
        ),
        public_tests=[
            (("*/15", 14, 4), [15, 30, 45, 0]),
            (("5,10-14/2", 5, 3), [10, 12, 14]),
        ],
        hidden_tests=[
            (("*", 58, 4), [59, 0, 1, 2]),
            (("0-5/2", 0, 0), []),
            (("60", 0, 1), None),
            (("10-5", 0, 1), None),
            (("*/0", 0, 1), None),
            (("", 0, 1), None),
            (("30", 30, 2), [30, 30]),
            (("1-3,2-4", 0, 4), [1, 2, 3, 4]),
        ],
        reference_solution="""def cron_next_minutes(expr: str, start_min: int, count: int) -> list[int] | None:
    if not isinstance(expr, str) or not expr.strip() or count < 0 or not (0 <= start_min <= 59):
        return None
    allowed = [False] * 60
    for part in expr.split(","):
        part = part.strip()
        if not part:
            return None
        if "/" in part:
            pieces = part.split("/")
            if len(pieces) != 2 or not pieces[1].isdigit():
                return None
            step = int(pieces[1])
            if step <= 0:
                return None
            rng_part = pieces[0]
        else:
            step = 1
            rng_part = part

        if rng_part == "*":
            lo, hi = 0, 59
        elif "-" in rng_part:
            bounds = rng_part.split("-")
            if len(bounds) != 2 or not bounds[0].isdigit() or not bounds[1].isdigit():
                return None
            lo, hi = int(bounds[0]), int(bounds[1])
            if not (0 <= lo <= hi <= 59):
                return None
        else:
            if not rng_part.isdigit():
                return None
            lo = hi = int(rng_part)
            if not (0 <= lo <= 59):
                return None
            if "/" in part:
                hi = 59

        for m in range(lo, hi + 1, step):
            allowed[m] = True

    if not any(allowed):
        return None
    res: list[int] = []
    cur = start_min
    while len(res) < count:
        cur = (cur + 1) % 60
        if allowed[cur]:
            res.append(cur)
    return res
""",
    ),
    Task(
        task_id="diff_dicts",
        seed=19,
        func_name="diff_dicts",
        signature="def diff_dicts(old: dict, new: dict) -> dict:",
        prompt=_wrap_prompt(
            "Recursively diff two nested dictionaries `old` and `new` and return "
            "`{\"added\": {...}, \"removed\": {...}, \"changed\": {...}}` keyed by dot-separated paths. "
            "Rules: if both `old[k]` and `new[k]` are `dict`s, recurse into them (unless one is empty `{}` and the other is non-empty `dict`, "
            "or recurse normally: e.g. `{}` vs `{\"x\": 1}` adds `\"k.x\": 1`; `{}` vs `{}` produces no diff). "
            "Otherwise, if `old[k]` and `new[k]` differ (including `True` vs `1` or `dict` vs non-`dict`), record `changed[path] = [old_val, new_val]`. "
            "Keys only in `new` go into `added[path] = new_val` (as leaf at the top missing key, do not flatten further); "
            "keys only in `old` go into `removed[path] = old_val`.",
            "def diff_dicts(old: dict, new: dict) -> dict:",
            "- diff_dicts({\"a\": 1, \"b\": {\"x\": 10}}, {\"a\": 2, \"b\": {\"x\": 10, \"y\": 20}}) -> "
            "{\"added\": {\"b.y\": 20}, \"removed\": {}, \"changed\": {\"a\": [1, 2]}}\n"
            "- diff_dicts({\"k\": 1}, {\"k\": True}) -> {\"added\": {}, \"removed\": {}, \"changed\": {\"k\": [1, True]}}",
        ),
        public_tests=[
            (({"a": 1, "b": {"x": 10}}, {"a": 2, "b": {"x": 10, "y": 20}}), {"added": {"b.y": 20}, "removed": {}, "changed": {"a": [1, 2]}}),
            (({"k": 1}, {"k": True}), {"added": {}, "removed": {}, "changed": {"k": [1, True]}}),
        ],
        hidden_tests=[
            (({}, {}), {"added": {}, "removed": {}, "changed": {}}),
            (({"a": {"x": 1}}, {"a": {"x": 1}}), {"added": {}, "removed": {}, "changed": {}}),
            (({"a": 1}, {"a": {"x": 1}}), {"added": {}, "removed": {}, "changed": {"a": [1, {"x": 1}]}}),
            (({"a": {"b": 1}, "c": 3}, {"a": {}}), {"added": {}, "removed": {"a.b": 1, "c": 3}, "changed": {}}),
            (({}, {"x": {"y": 1}}), {"added": {"x": {"y": 1}}, "removed": {}, "changed": {}}),
        ],
        reference_solution="""def diff_dicts(old: dict, new: dict) -> dict:
    added: dict = {}
    removed: dict = {}
    changed: dict = {}

    def walk(o: dict, n: dict, prefix: str) -> None:
        for k in o:
            path = f"{prefix}.{k}" if prefix else str(k)
            if k not in n:
                removed[path] = o[k]
            else:
                ov, nv = o[k], n[k]
                if isinstance(ov, dict) and isinstance(nv, dict):
                    walk(ov, nv, path)
                elif type(ov) is not type(nv) or ov != nv:
                    changed[path] = [ov, nv]
        for k in n:
            if k not in o:
                path = f"{prefix}.{k}" if prefix else str(k)
                added[path] = n[k]

    walk(old, new, "")
    return {"added": added, "removed": removed, "changed": changed}
""",
    ),
]


TASK_BY_ID: dict[str, Task] = {t.task_id: t for t in TASKS}
TASK_BY_SEED: dict[int, Task] = {t.seed: t for t in TASKS}
