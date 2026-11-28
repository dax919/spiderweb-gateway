"""Check LLM tool calls against the role policy ("the web")."""

WILDCARD = "*"


def check_tool_calls(role_policy: dict, tool_calls: list[dict]) -> list[str]:
    """Return a list of violations. An empty list means: allowed."""
    violations = []
    allowed_tools = role_policy.get("allowed_tools", [])
    max_results = role_policy.get("limits", {}).get("max_results")

    for call in tool_calls:
        name = call["name"]
        args = call["arguments"]

        if name not in allowed_tools:
            violations.append(f"tool_not_allowed:{name}")

        if "_unparseable" in args:
            violations.append(f"unparseable_arguments:{name}")
            continue

        if role_policy.get("forbid_wildcards") and any(
            WILDCARD in str(value) for value in args.values()
        ):
            violations.append(f"wildcard_argument:{name}")

        limit = args.get("limit")
        if limit is not None and max_results is not None:
            try:
                if int(limit) > max_results:
                    violations.append(f"limit_exceeded:{name}:{limit}>{max_results}")
            except (TypeError, ValueError):
                violations.append(f"invalid_limit:{name}")

    return violations