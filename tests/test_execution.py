from app.execution.result_handler import (
	process_tool_result,
	create_execution_summary
)


def test_successful_result():
	result = process_tool_result(
		"calculator",
		{
			"success": True,
			"result": 500
		}
	)

	assert result["status"] == "success"
	assert result["observation"] == 500


def test_failed_result():
	result = process_tool_result(
		"calculator",
		{
			"success": False,
			"error": "Division by zero"
		}
	)

	assert result["status"] == "failed"


def test_execution_summary():
	history = [
		{
			"result": {
				"success": True
			}
		},
		{
			"result": {
				"success": False
			}
		}
	]

	summary = create_execution_summary(history)

	assert summary["total_executions"] == 2
	assert summary["successful_executions"] == 1
	assert summary["failed_executions"] == 1
