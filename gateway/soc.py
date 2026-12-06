"""SOC endpoints: review frozen employees, release or confirm an incident."""
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse

from gateway.events import log_event
from gateway.freeze import confirm_incident, list_frozen, release
from gateway.identity import Employee, get_employee

router = APIRouter(prefix="/soc")

SOC_ROLE = "soc"
PAGE = Path(__file__).parent / "static" / "soc.html"


def require_soc(employee: Employee = Depends(get_employee)) -> Employee:
    """Only employees with the SOC role may use these endpoints."""
    if employee.role != SOC_ROLE:
        log_event("soc_access_denied", employee_id=employee.employee_id, role=employee.role)
        raise HTTPException(status_code=403, detail="SOC role required")
    return employee


@router.get("", response_class=HTMLResponse)
def soc_page() -> str:
    return PAGE.read_text(encoding="utf-8")


@router.get("/freezes")
def get_freezes(analyst: Employee = Depends(require_soc)) -> list[dict]:
    return list_frozen()


@router.post("/freezes/{employee_id}/release")
def release_employee(employee_id: str, analyst: Employee = Depends(require_soc)) -> dict:
    if not release(employee_id):
        raise HTTPException(status_code=409, detail="Not frozen or incident confirmed")
    log_event("soc_release", employee_id=employee_id, analyst_id=analyst.employee_id)
    return {"status": "released"}


@router.post("/freezes/{employee_id}/confirm")
def confirm_employee(employee_id: str, analyst: Employee = Depends(require_soc)) -> dict:
    if not confirm_incident(employee_id):
        raise HTTPException(status_code=404, detail="Not frozen")
    log_event(
        "soc_incident_confirmed",
        severity="critical",
        employee_id=employee_id,
        analyst_id=analyst.employee_id,
    )
    return {"status": "incident"}