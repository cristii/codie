from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import textwrap
import time
from dataclasses import dataclass
from pathlib import Path

from codie.constants import RUN_TIMEOUT_SECONDS


@dataclass(frozen=True)
class RunResult:
    passed: bool
    output: str
    runtime_ms: int


def run_python_solution(code: str, tests: list[dict], timeout: float = RUN_TIMEOUT_SECONDS) -> RunResult:
    harness = _build_harness(code, tests)
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="codie-run-") as tmp:
        path = Path(tmp) / "solution_test.py"
        path.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(path)],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return RunResult(False, f"Timed out after {timeout:.1f}s", int((time.perf_counter() - start) * 1000))
    runtime_ms = int((time.perf_counter() - start) * 1000)
    output = (proc.stdout + proc.stderr).strip()
    return RunResult(proc.returncode == 0, output, runtime_ms)


def _build_harness(code: str, tests: list[dict]) -> str:
    payload = json.dumps(tests)
    return (
        code
        + "\n\n"
        + textwrap.dedent(
            f"""
            import json

            def _codie_run():
                tests = json.loads({payload!r})
                passed = 0
                for idx, case in enumerate(tests, 1):
                    fn = globals()[case["function"]]
                    result = fn(*case.get("args", []))
                    expected = case["expected"]
                    if result != expected:
                        print(f"case {{idx}} failed: expected {{expected!r}}, got {{result!r}}")
                        raise SystemExit(1)
                    print(f"case {{idx}} passed")
                    passed += 1
                print(f"{{passed}}/{{len(tests)}} passed")

            if __name__ == "__main__":
                _codie_run()
            """
        )
    )
