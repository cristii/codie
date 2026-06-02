from __future__ import annotations

from codie.practice.runner import RunResult


def summarize_result(result: RunResult) -> str:
    status = "PASS" if result.passed else "FAIL"
    return f"{status} in {result.runtime_ms}ms\n{result.output}"
