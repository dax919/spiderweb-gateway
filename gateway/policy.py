"""Load role policies from YAML."""
from pathlib import Path

import yaml

POLICY_FILE = Path("policies/roles.yaml")


def load_policies() -> dict:
    with POLICY_FILE.open(encoding="utf-8") as f:
        return yaml.safe_load(f)["roles"]


POLICIES = load_policies()


def get_role_policy(role: str) -> dict | None:
    return POLICIES.get(role)