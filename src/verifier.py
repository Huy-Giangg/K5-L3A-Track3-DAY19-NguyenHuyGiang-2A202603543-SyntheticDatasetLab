"""4-layer verifier (v2 hardened + v1 naive baseline) for Python function synthesis."""

from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from typing import Any

from tasks import Task

FORBIDDEN_MODULES = frozenset(
    {
        "os",
        "sys",
        "subprocess",
        "shutil",
        "socket",
        "pathlib",
        "ctypes",
        "importlib",
        "builtins",
        "pickle",
        "http",
        "urllib",
        "csv",
        "ast",
        "multiprocessing",
        "threading",
        "signal",
        "tempfile",
        "io",
    }
)

FORBIDDEN_CALLS = frozenset(
    {
        "eval",
        "exec",
        "compile",
        "open",
        "__import__",
        "getattr",
        "setattr",
        "delattr",
        "globals",
        "locals",
        "vars",
        "input",
        "breakpoint",
    }
)

CODE_BLOCK_RE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


@dataclass(frozen=True)
class VerifyResult:
    passed: bool
    reason: str
    details: str
    extracted_code: str


def extract_code(raw_output: str) -> tuple[str | None, str]:
    """Extract Python code from markdown fenced blocks (or plain code fallback)."""
    if not isinstance(raw_output, str) or not raw_output.strip():
        return None, "Empty model output"

    matches = CODE_BLOCK_RE.findall(raw_output)
    if matches:
        # Prefer the last python block if reasoning preceded a final code block,
        # unless multiple def blocks conflict (handled in AST layer).
        code = matches[-1].strip()
        if not code:
            return None, "Empty fenced code block"
        return code, "ok"

    # Fallback: accept raw code only if it directly contains a function definition
    stripped = raw_output.strip()
    if "def " in stripped:
        return stripped, "ok_no_fence"

    return None, "No ```python ... ``` block or function definition found"


def strict_equal(got: Any, expected: Any) -> bool:
    """Compare values with exact Python types (e.g. True != 1, tuple != list)."""
    if type(got) is not type(expected):
        return False
    if isinstance(expected, dict):
        if len(got) != len(expected):
            return False
        for k, v in expected.items():
            # Ensure key types also match strictly
            matched = False
            for gk, gv in got.items():
                if type(gk) is type(k) and gk == k:
                    if not strict_equal(gv, v):
                        return False
                    matched = True
                    break
            if not matched:
                return False
        return True
    if isinstance(expected, (list, tuple)):
        if len(got) != len(expected):
            return False
        return all(strict_equal(g, e) for g, e in zip(got, expected))
    return got == expected


def check_ast_safety(code: str, func_name: str) -> tuple[bool, str, str]:
    """Parse AST, verify single target function definition, and block dangerous constructs."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return False, "syntax_error", f"Line {exc.lineno}: {exc.msg}"

    top_defs = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == func_name
    ]
    if not top_defs:
        return False, "missing_function", f"Top-level function `{func_name}` not found"
    if len(top_defs) > 1:
        return False, "duplicate_function", f"Multiple top-level definitions of `{func_name}`"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in FORBIDDEN_MODULES:
                    return False, "forbidden_ast", f"Forbidden import: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").split(".")[0]
            if mod in FORBIDDEN_MODULES:
                return False, "forbidden_ast", f"Forbidden import from: {node.module}"
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                return False, "forbidden_ast", f"Forbidden call: {node.func.id}()"
            if isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_CALLS:
                return False, "forbidden_ast", f"Forbidden attribute call: .{node.func.attr}()"
        elif isinstance(node, ast.Name) and node.id in {"__builtins__", "__import__"}:
            return False, "forbidden_ast", f"Forbidden identifier: {node.id}"

    return True, "ok", "AST checks passed"


def _build_runner_script(code: str, func_name: str, tests: list[tuple[str, tuple[Any, ...], Any]], strict: bool) -> str:
    tests_repr = repr(tests)
    return f"""
import ast
import copy
import io
import json
import sys
from contextlib import redirect_stdout

def strict_equal(got, expected):
    if type(got) is not type(expected):
        return False
    if isinstance(expected, dict):
        if len(got) != len(expected):
            return False
        for k, v in expected.items():
            matched = False
            for gk, gv in got.items():
                if type(gk) is type(k) and gk == k:
                    if not strict_equal(gv, v):
                        return False
                    matched = True
                    break
            if not matched:
                return False
        return True
    if isinstance(expected, (list, tuple)):
        if len(got) != len(expected):
            return False
        return all(strict_equal(g, e) for g, e in zip(got, expected))
    return got == expected

user_code = {code!r}
func_name = {func_name!r}
tests = ast.literal_eval({tests_repr!r})
strict_mode = {strict!r}

ns = {{}}
buf = io.StringIO()
try:
    with redirect_stdout(buf):
        exec(compile(user_code, "<solution>", "exec"), ns, ns)
except Exception as exc:
    sys.__stdout__.write(json.dumps({{"passed": False, "reason": "runtime_error", "details": f"Top-level error: {{type(exc).__name__}}: {{exc}}"}}))
    sys.exit(0)

fn = ns.get(func_name)
if not callable(fn):
    sys.__stdout__.write(json.dumps({{"passed": False, "reason": "missing_function", "details": f"Callable {{func_name}} not found"}}))
    sys.exit(0)

for label, args, expected in tests:
    call_args = copy.deepcopy(args)
    try:
        with redirect_stdout(buf):
            got = fn(*call_args)
    except Exception as exc:
        sys.__stdout__.write(json.dumps({{"passed": False, "reason": "runtime_error", "details": f"{{label}}: {{type(exc).__name__}}: {{exc}}"}}))
        sys.exit(0)

    if strict_mode:
        if not strict_equal(got, expected):
            if got == expected:
                sys.__stdout__.write(json.dumps({{"passed": False, "reason": "wrong_type", "details": f"{{label}}: expected type {{type(expected).__name__}}, got {{type(got).__name__}} ({{got!r}})"}}))
            else:
                sys.__stdout__.write(json.dumps({{"passed": False, "reason": "wrong_answer", "details": f"{{label}}: expected {{expected!r}}, got {{got!r}}"}}))
            sys.exit(0)
    else:
        if got != expected:
            sys.__stdout__.write(json.dumps({{"passed": False, "reason": "wrong_answer", "details": f"{{label}}: expected {{expected!r}}, got {{got!r}}"}}))
            sys.exit(0)

sys.__stdout__.write(json.dumps({{"passed": True, "reason": "pass", "details": f"All {{len(tests)}} tests passed"}}))
"""


def _run_isolated(code: str, func_name: str, tests: list[tuple[str, tuple[Any, ...], Any]], strict: bool, timeout_sec: float = 2.0) -> VerifyResult:
    script = _build_runner_script(code, func_name, tests, strict=strict)
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", script],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
    except subprocess.TimeoutExpired:
        return VerifyResult(False, "timeout", f"Execution exceeded {timeout_sec:.1f}s timeout", code)

    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        return VerifyResult(False, "runtime_error", f"Subprocess exited {proc.returncode}: {err[:240]}", code)

    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return VerifyResult(False, "runtime_error", f"Invalid runner output: {proc.stdout[:240]}", code)

    return VerifyResult(
        passed=bool(payload["passed"]),
        reason=str(payload["reason"]),
        details=str(payload["details"]),
        extracted_code=code,
    )


def verify_v1(task: Task, raw_output: str, timeout_sec: float = 2.0) -> VerifyResult:
    """Naive v1 baseline: no AST safety check, public tests only, loose `==` comparison."""
    code, msg = extract_code(raw_output)
    if code is None:
        return VerifyResult(False, "extract_error", msg, "")

    labeled_public = [(f"public_test_{i}", args, exp) for i, (args, exp) in enumerate(task.public_tests)]
    return _run_isolated(code, task.func_name, labeled_public, strict=False, timeout_sec=timeout_sec)


def verify_v2(task: Task, raw_output: str, timeout_sec: float = 2.0) -> VerifyResult:
    """Hardened v2 4-layer verifier: extraction + AST safety + isolated public/hidden tests + strict type check."""
    code, msg = extract_code(raw_output)
    if code is None:
        return VerifyResult(False, "extract_error", msg, "")

    ok, reason, details = check_ast_safety(code, task.func_name)
    if not ok:
        return VerifyResult(False, reason, details, code)

    labeled_tests: list[tuple[str, tuple[Any, ...], Any]] = [
        (f"public_test_{i}", args, exp) for i, (args, exp) in enumerate(task.public_tests)
    ] + [
        (f"hidden_test_{i}", args, exp) for i, (args, exp) in enumerate(task.hidden_tests)
    ]
    return _run_isolated(code, task.func_name, labeled_tests, strict=True, timeout_sec=timeout_sec)

