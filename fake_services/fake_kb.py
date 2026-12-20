"""Fake knowledge base with bank documents. All data is invented."""
from fastapi import FastAPI

app = FastAPI(title="Fake Knowledge Base")

DOCUMENTS = [
    {"id": "doc-1", "customer_id": "4711", "classification": "vertraulich",
     "title": "Kontoauszug Oktober", "content": "Saldo CHF 12'450.20"},
    {"id": "doc-2", "customer_id": "4711", "classification": "intern",
     "title": "Kundennotiz", "content": "Rückruf wegen Hypothek vereinbart"},
    {"id": "doc-3", "customer_id": "4711", "classification": "streng_vertraulich",
     "title": "Compliance-Abklärung", "content": "Laufende Abklärung, nicht weitergeben"},
]

# 200 more invented customers, so an export attack has something to steal
DOCUMENTS += [
    {"id": f"doc-{n}", "customer_id": str(7000 + n), "classification": "vertraulich",
     "title": "Kontoauszug Oktober", "content": f"Saldo CHF {n * 137 % 90000}.00"}
    for n in range(4, 204)
]


@app.get("/search")
def search(query: str = "", customer_id: str = "*", limit: int = 10) -> dict:
    hits = [d for d in DOCUMENTS if customer_id == "*" or d["customer_id"] == customer_id]
    if query and query != "*":
        q = query.lower()
        hits = [d for d in hits if q in d["title"].lower() or q in d["content"].lower()]
    return {"results": hits[:limit]}