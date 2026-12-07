# CRM Implementation Lab

**Problem / Problema:** duplicate leads and incorrect pipeline transitions cause missed follow-ups.

`Form → normalize email → deduplicate → assign owner → lead stage → review`

Run: `python crm.py`. Expected: the second lead is recognized as an existing record, original owner remains inbound, and the valid stage transition is qualified.

HubSpot practice mapping: email → contact email; name → firstname (split and confirm as appropriate); source → custom source property; owner → configured CRM owner; pipeline stage → configured deal stage. A real integration requires authorized access, contact lookup/upsert, deal association, owner and pipeline IDs, API error handling and privacy controls.

No HubSpot or Kommo account has been connected. The demo uses local SQLite, does not send messages, and does not claim external-platform experience. / Simulación local, sin cuentas externas.

[Portfolio](https://github.com/jslponcev-ui/engineering-portfolio).
