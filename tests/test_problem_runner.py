from codie.practice.runner import run_python_solution


def test_runner_executes_python_tests() -> None:
    code = "def add(a, b):\n    return a + b\n"
    result = run_python_solution(
        code,
        [{"function": "add", "args": [2, 3], "expected": 5}],
        timeout=2,
    )
    assert result.passed
    assert "1/1 passed" in result.output


def test_runner_reports_failures() -> None:
    code = "def add(a, b):\n    return a - b\n"
    result = run_python_solution(
        code,
        [{"function": "add", "args": [2, 3], "expected": 5}],
        timeout=2,
    )
    assert not result.passed
    assert "failed" in result.output


def test_runner_times_out() -> None:
    code = "def spin():\n    while True:\n        pass\n"
    result = run_python_solution(code, [{"function": "spin", "args": [], "expected": None}], timeout=0.2)
    assert not result.passed
    assert "Timed out" in result.output
