from app.reliability.error_handler import handle_error


def test_validation_error():
    result = handle_error(ValueError("Invalid input"))

    assert result["success"] is False
    assert result["error_type"] == "validation"


def test_permission_error():
    result = handle_error(PermissionError("Access denied"))

    assert result["error_type"] == "permission"


def test_timeout_error():
    result = handle_error(TimeoutError())

    assert result["error_type"] == "timeout"


def test_connection_error():
    result = handle_error(ConnectionError())

    assert result["error_type"] == "connection"


def test_unknown_error():
    result = handle_error(Exception("Something failed"))

    assert result["error_type"] == "internal"
