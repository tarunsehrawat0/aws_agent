from datetime import datetime, timezone

from app.governance.audit import log_event


_approval_requests = {}

SENSITIVE_TOOLS = {
    "file_delete",
    "send_email",
    "database_write",
    "execute_shell_command"
}


def requires_approval(tool_name: str) -> bool:
    return tool_name in SENSITIVE_TOOLS


def request_approval(action: str, details: dict) -> dict:
    approval_id = f"approval-{len(_approval_requests) + 1}"

    request = {
        "approval_id": approval_id,
        "action": action,
        "details": details,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    _approval_requests[approval_id] = request
    return request


def get_approval(approval_id: str):
    return _approval_requests.get(approval_id)


def approve_request(approval_id: str):
    request = get_approval(approval_id)

    if request is None:
        raise ValueError("Approval request not found.")

    if request["status"] != "pending":
        raise ValueError("Approval request is no longer pending.")

    decided_at = datetime.now(timezone.utc).isoformat()
    log_event(
        event_type="approval_approved",
        details={
            "approval_id": approval_id,
            "action": request["action"]
        }
    )
    request["status"] = "approved"
    request["decided_at"] = decided_at

    return request


def reject_request(approval_id: str):
    request = get_approval(approval_id)

    if request is None:
        raise ValueError("Approval request not found.")

    if request["status"] != "pending":
        raise ValueError("Approval request is no longer pending.")

    decided_at = datetime.now(timezone.utc).isoformat()
    log_event(
        event_type="approval_rejected",
        details={
            "approval_id": approval_id,
            "action": request["action"]
        }
    )
    request["status"] = "rejected"
    request["decided_at"] = decided_at

    return request
