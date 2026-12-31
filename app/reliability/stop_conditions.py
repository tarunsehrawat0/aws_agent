from time import monotonic


MAX_TOOL_CALLS = 10
MAX_FAILURES = 3
MAX_EXECUTION_SECONDS = 120


def should_stop(
    tool_calls: int,
    failures: int,
    start_time: float,
    task_completed: bool = False
) -> dict:

    elapsed_time = monotonic() - start_time

    if task_completed:
        return {
            "stop": True,
            "reason": "Task completed successfully."
        }

    if tool_calls >= MAX_TOOL_CALLS:
        return {
            "stop": True,
            "reason": "Maximum tool calls reached."
        }

    if failures >= MAX_FAILURES:
        return {
            "stop": True,
            "reason": "Maximum failures reached."
        }

    if elapsed_time >= MAX_EXECUTION_SECONDS:
        return {
            "stop": True,
            "reason": "Maximum execution time exceeded."
        }

    return {
        "stop": False,
        "reason": "Execution can continue."
    }