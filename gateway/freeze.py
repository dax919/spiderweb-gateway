"""Track employees whose AI access is frozen (in memory for now)."""
from datetime import datetime, timezone

_frozen: dict[str, dict] = {}


def freeze(employee_id: str, violations: list[str]) -> None:
    _frozen[employee_id] = {
        "since": datetime.now(timezone.utc).isoformat(),
        "violations": violations,
    }


def is_frozen(employee_id: str) -> bool:
    return employee_id in _frozen