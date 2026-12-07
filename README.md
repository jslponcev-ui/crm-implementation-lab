# CRM Implementation Lab | Gestión comercial

[![Tests](https://github.com/jslponcev-ui/crm-implementation-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/jslponcev-ui/crm-implementation-lab/actions/workflows/tests.yml)

Practice project: normalize and deduplicate leads, assign ownership, enforce valid sales-stage transitions, calculate conversion metrics and prepare contacts for synchronization with HubSpot.

```mermaid
flowchart LR
 A[Lead form] --> B[Validation and normalization]
 B --> C[(Local CRM)]
 C --> D[Pipeline report]
 B --> E[Opt-in HubSpot contact adapter]
 E --> F[Lookup existing contact]
 F --> G[Create only if absent]
```

## Reproduce locally
```bash
python crm.py
python pipeline_report.py
python hubspot_sync.py
python -m unittest discover -v
```

The report fixture contains five leads, one in each stage, with a 50% win rate among the two closed leads. All data are synthetic. The default HubSpot command is a dry run and sends no data.

## HubSpot test portal (optional)
Use an authorized disposable test portal and an access token with contact read/write permissions, set in the environment as HUBSPOT_TOKEN. Never commit the token. Confirm the account is a test account before running `python hubspot_sync.py --apply --confirm-test-portal`. It creates only the synthetic demo contact if absent, leaves existing records untouched and does not send any email. The command's confirmation is an operator assertion, not automatic proof of a sandbox. Do not use real customer data.

The adapter uses HubSpot's CRM v3 contact endpoints. It handles existing contacts, missing contacts, conflicting creation, rate-limit errors and invalid input. It does not retry ambiguous writes. [Reference](https://developers.hubspot.com/blog/a-developers-guide-to-hubspot-crm-objects-contacts-object).

**Validation scope:** automated tests use a mocked HTTP transport; no actual HubSpot portal or credentials have been connected. Deal association, external owner mapping, OAuth installation and production synchronization remain outside this demo.

## Español
El laboratorio reproduce una operación comercial: recepción, asignación de leads, control de duplicados, transición de etapas y cálculo de conversión. La integración con HubSpot está implementada como un adaptador opcional; las pruebas de contrato son simuladas, no acreditan una ejecución real en HubSpot. El proyecto utiliza IA como apoyo y datos ficticios.

[Main portfolio](https://github.com/jslponcev-ui/engineering-portfolio).
