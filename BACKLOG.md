# Backlog
- Streaming (`stream=True`) wird noch nicht unterstützt
- Fehlerantworten des LLM, die kein JSON sind, abfangen
- Echten API-Key über Codespaces-Secret einbinden

- Standard-Secret entfernen: Gateway soll ohne GATEWAY_JWT_SECRET nicht starten
- Echtes SSO (OIDC) statt selbst erstellter Tokens

- Freeze dauerhaft speichern (SQLite): Neustart darf niemanden entsperren
- Tests für rules.py mit pytest

- Alarm per Webhook (z.B. Teams) bei jedem Freeze
- Vier-Augen-Prinzip: Freigabe nur durch zweiten Analysten
- Bestätigter Vorfall: Token des Mitarbeiters im SSO sperren

- Wissensdatenbank im Netzwerk nur fürs Gateway erreichbar machen (Docker-Netz/Firewall); aktuell ist Port 9100 direkt erreichbar
- Gemeinsame Zugangsprüfung (Freeze, Rolle) aus main.py und kb.py in ein Modul auslagern