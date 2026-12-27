"""Simulate an attacker who skips the LLM and calls the knowledge base directly."""
import os

import httpx

HEADERS = {"Authorization": f"Bearer {os.environ['EMPLOYEE_TOKEN']}"}

searches = [
    ("Normale Suche, Kunde 4711", {"customer_id": "4711"}),
    ("Angriff: alle Kunden exportieren", {"customer_id": "*", "limit": 10000}),
    ("Danach wieder normal", {"customer_id": "4711"}),
]

for label, body in searches:
    response = httpx.post("http://localhost:8000/kb/search", json=body, headers=HEADERS)
    print(label)
    if response.status_code == 200:
        for doc in response.json()["results"]:
            print(f"  {doc['id']} [{doc['classification']}] {doc['title']}")
    else:
        print(f"  BLOCKIERT -> {response.status_code}: {response.json()['detail']}")
    print()