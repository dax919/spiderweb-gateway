"""Spiderweb Gateway: sits between AI clients and the LLM API."""
import json
import os

import httpx
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from gateway.events import log_event
from gateway.freeze import freeze, is_frozen
from gateway.identity import Employee, get_employee
from gateway.policy import get_role_policy
from gateway.rules import check_tool_calls
from gateway.soc import router as soc_router
from gateway.kb import router as kb_router

UPSTREAM_URL = os.getenv("UPSTREAM_URL", "http://localhost:9000")
UPSTREAM_API_KEY = os.getenv("UPSTREAM_API_KEY", "fake-key")

app = FastAPI(title="Spiderweb Gateway")
app.include_router(kb_router)
app.include_router(soc_router)


def extract_tool_calls(response_body: dict) -> list[dict]:
    """Return tool calls from an LLM response with arguments parsed to dicts."""
    choices = response_body.get("choices") or [{}]
    message = choices[0].get("message", {})
    tool_calls = []
    for call in message.get("tool_calls") or []:
        function = call.get("function", {})
        raw_args = function.get("arguments") or "{}"
        try:
            arguments = json.loads(raw_args)
        except json.JSONDecodeError:
            arguments = {"_unparseable": raw_args}
        tool_calls.append({"name": function.get("name"), "arguments": arguments})
    return tool_calls


@app.post("/v1/chat/completions")
async def chat_completions(
    request: Request, employee: Employee = Depends(get_employee)
) -> JSONResponse:
    who = {"employee_id": employee.employee_id, "role": employee.role}

    # 1. Frozen employees get nothing, not even a call to the LLM
    if is_frozen(employee.employee_id):
        log_event("blocked_frozen", **who)
        return JSONResponse(
            status_code=423,
            content={"detail": "AI access frozen. Contact the SOC team."},
        )

    # 2. Unknown role: fail closed
    role_policy = get_role_policy(employee.role)
    if role_policy is None:
        log_event("unknown_role", **who)
        return JSONResponse(status_code=403, content={"detail": "Access denied."})

    body = await request.json()
    async with httpx.AsyncClient(timeout=60) as client:
        upstream = await client.post(
            f"{UPSTREAM_URL}/v1/chat/completions",
            json=body,
            headers={"Authorization": f"Bearer {UPSTREAM_API_KEY}"},
        )
    response_body = upstream.json()
    tool_calls = extract_tool_calls(response_body)

    # 3. Check the LLM's planned actions against the web
    violations = check_tool_calls(role_policy, tool_calls)
    if violations:
        freeze(employee.employee_id, employee.role, violations)
        log_event(
            "freeze",
            severity="high",
            violations=violations,
            tool_calls=tool_calls,
            **who,
        )
        return JSONResponse(
            status_code=403,
            content={"detail": "Action blocked by policy. AI access frozen."},
        )

    log_event("llm_response", decision="allowed", tool_calls=tool_calls, **who)
    return JSONResponse(content=response_body, status_code=upstream.status_code)