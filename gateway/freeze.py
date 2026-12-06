"""Track employees whose AI access is frozen (in memory for now)."""
from datetime import datetime, timezone

_frozen: dict[str, dict] = {}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def freeze(employee_id: str, role: str, violations: list[str]) -> None:
    _frozen[employee_id] = {
        "employee_id": employee_id,
        "role": role,
        "since": _now(),
        "violations": violations,
        "status": "frozen",
    }


def is_frozen(employee_id: str) -> bool:
    return employee_id in _frozen


def list_frozen() -> list[dict]:
    return list(_frozen.values())


def release(employee_id: str) -> bool:
    """Unfreeze. Not possible once an incident is confirmed."""
    record = _frozen.get(employee_id)
    if record is None or record["status"] != "frozen":
        return False
    del _frozen[employee_id]
    return True


def confirm_incident(employee_id: str) -> bool:
    """Mark as confirmed attack. The employee stays blocked."""
    record = _frozen.get(employee_id)
    if record is None:
        return False
    record["status"] = "incident"
    record["confirmed_at"] = _now()
    return True