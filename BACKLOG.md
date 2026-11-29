# Backlog
- Streaming (`stream=True`) wird noch nicht unterstützt
- Fehlerantworten des LLM, die kein JSON sind, abfangen
- Echten API-Key über Codespaces-Secret einbinden

- Standard-Secret entfernen: Gateway soll ohne GATEWAY_JWT_SECRET nicht starten
- Echtes SSO (OIDC) statt selbst erstellter Tokens

- Freeze dauerhaft speichern (SQLite): Neustart darf niemanden entsperren
- Tests für rules.py mit pytest