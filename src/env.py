"""Environment wrapper (reset / actions / step / verify) for Python function synthesis."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from tasks import TASK_BY_SEED, Task
from verifier import VerifyResult, verify_v2


@dataclass
class EnvState:
    seed: int
    task: Task
    attempts: int
    last_result: VerifyResult | None


class CodeEnv:
    """Single-turn/multi-attempt coding environment with deterministic seed reset and verifier."""

    actions: tuple[str, ...] = ("submit_code(raw_output)",)

    def __init__(self, timeout_sec: float = 2.0) -> None:
        self.timeout_sec = timeout_sec
        self.state: EnvState | None = None

    def reset(self, seed: int) -> dict[str, Any]:
        if seed not in TASK_BY_SEED:
            raise KeyError(f"Unknown seed {seed}; valid seeds are 0..{len(TASK_BY_SEED) - 1}")
        task = TASK_BY_SEED[seed]
        self.state = EnvState(seed=seed, task=task, attempts=0, last_result=None)
        return {
            "task_id": task.task_id,
            "seed": task.seed,
            "func_name": task.func_name,
            "prompt": task.prompt,
        }

    def step(self, raw_output: str) -> dict[str, Any]:
        if self.state is None:
            raise RuntimeError("Call reset(seed) before step()")
        self.state.attempts += 1
        result = self.verify(raw_output)
        self.state.last_result = result
        return {
            "passed": result.passed,
            "reason": result.reason,
            "details": result.details,
            "attempts": self.state.attempts,
            "done": result.passed,
        }

    def verify(self, raw_output: str) -> VerifyResult:
        if self.state is None:
            raise RuntimeError("Call reset(seed) before verify()")
        return verify_v2(self.state.task, raw_output, timeout_sec=self.timeout_sec)

