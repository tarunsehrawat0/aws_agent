from datetime import datetime, timezone


def handle_error(error: Exception) -> dict:
    """Convert exceptions into structured error responses."""

    if isinstance(error, TimeoutError):
        error_type = "timeout"
        message = "The operation took too long."

    elif isinstance(error, PermissionError):
        error_type = "permission"
        message = "The agent does not have permission."

    elif isinstance(error, ValueError):
        error_type = "validation"
        message = str(error)

    elif isinstance(error, ConnectionError):
        error_type = "connection"
        message = "Unable to connect to the required service."

    else:
        error_type = "internal"
        message = "An unexpected error occurred."

    return {
        "success": False,
        "error_type": error_type,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
