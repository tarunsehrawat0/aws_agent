import asyncio

from app.governance import audit
from app.governance.approval import approve_request, request_approval
from app.execution import tool_executor


def test_audit_logging(tmp_path, monkeypatch):
    monkeypatch.setattr(
        audit,
        "DATABASE_PATH",
        tmp_path / "agent_audit.db"
    )

    audit.initialize_audit_database()

    event_id = audit.log_event(
        event_type="agent_started",
        details={
            "agent": "research",
            "status": "started"
        },
        session_id="test-session"
    )

    assert event_id is not None

    logs = audit.get_audit_logs(limit=10)

    assert len(logs) > 0
    assert logs[0]["event_type"] == "agent_started"


def test_sensitive_tool_requires_approval(
    tmp_path,
    monkeypatch
):
    monkeypatch.setattr(
        audit,
        "DATABASE_PATH",
        tmp_path / "agent_audit.db"
    )
    monkeypatch.setattr(
        tool_executor,
        "check_tool_permission",
        lambda _agent, _tool: None
    )

    executed = []
    monkeypatch.setattr(
        tool_executor,
        "get_tool",
        lambda _tool: {
            "handler": lambda **_arguments: executed.append(True)
        }
    )

    result = asyncio.run(
        tool_executor.execute_tool(
            "send_email",
            {"to": "user@example.com"},
            "general"
        )
    )

    assert result["success"] is False
    assert result["approval_required"] is True
    assert executed == []


def test_approval_decision_is_audited(tmp_path, monkeypatch):
    monkeypatch.setattr(
        audit,
        "DATABASE_PATH",
        tmp_path / "agent_audit.db"
    )

    approval = request_approval(
        action="tool_execution",
        details={"tool_name": "send_email"}
    )
    decided = approve_request(approval["approval_id"])

    assert decided["status"] == "approved"
    logs = audit.get_audit_logs(limit=10)
    assert logs[0]["event_type"] == "approval_approved"
    assert logs[0]["details"]["approval_id"] == approval["approval_id"]
