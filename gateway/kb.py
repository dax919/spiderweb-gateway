"""Knowledge base proxy: every search goes through the web, with or without the LLM."""
import os

import httpx
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from gateway.events import log_event
from gateway.freeze import freeze, is_frozen
from gateway.identity import Employee, get_employee
from gateway.policy import get_role_policy
from gateway.rules import check_tool_calls

KB_URL = os.getenv("KB_URL", "http://localhost:9100")

router = APIRouter(prefix="/kb")


class SearchRequest(BaseModel):
    query: str = ""
    customer_id: str
    limit: int = 10


@router.post("/search")
async def search(req: SearchRequest, employee: Employee = Depends(get_employee)) -> JSONResponse:
    who = {"employee_id": employee.employee_id, "role": employee.role, "source": "kb"}

    if is_frozen(employee.employee_id):
        log_event("blocked_frozen", **who)
        return JSONResponse(status_code=423, content={"detail": "AI access frozen. Contact the SOC team."})

    role_policy = get_role_policy(employee.role)
    if role_policy is None:
        log_event("unknown_role", **who)
        return JSONResponse(status_code=403, content={"detail": "Access denied."})

    # Same rules as for LLM tool calls: one policy, two checkpoints
    call = {"name": "search_knowledge_base", "arguments": req.model_dump()}
    violations = check_tool_calls(role_policy, [call])
    if violations:
        freeze(employee.employee_id, employee.role, violations)
        log_event("freeze", severity="high", violations=violations, request=req.model_dump(), **who)
        return JSONResponse(status_code=403, content={"detail": "Action blocked by policy. AI access frozen."})

    async with httpx.AsyncClient(timeout=30) as client:
        upstream = await client.get(f"{KB_URL}/search", params=req.model_dump())
    results = upstream.json().get("results", [])

    # Only return what this role may see; missing setting = nothing (fail closed)
    allowed = set(role_policy.get("allowed_classifications", []))
    visible = [d for d in results if d.get("classification") in allowed]

    log_event(
        "kb_access",
        documents=len(visible),
        withheld=len(results) - len(visible),
        customer_ids=sorted({d["customer_id"] for d in visible}),
        **who,
    )
    return JSONResponse(content={"results": visible})