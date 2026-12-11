# Rxai AI Agent

Rxai is an early-stage, safety-bounded business-operations assistant. The target design uses n8n as its primary workflow orchestrator for schedules, webhooks, routing, and approved tool adapters. This repository currently contains discovery catalogs, one n8n catalog-sync prototype, architecture/research notes, and a tested deterministic opportunity-scoring primitive. **It is not a deployed or production-ready autonomous business system, and it does not guarantee revenue.**

## Repository map

- [`GITHUB_TOOLS_CATALOG.md`](GITHUB_TOOLS_CATALOG.md) — GitHub project discovery catalog.
- [`skills.md`](skills.md), [`prompt.md`](prompt.md), [`jailbreak.md`](jailbreak.md), [`workflows.md`](workflows.md) — categorized repository link catalogs. Listings are not security or license approvals.
- [`research/repository_inventory.md`](research/repository_inventory.md) — inspected repository baseline and verification notes.
- [`research/external_repositories.md`](research/external_repositories.md) — extracted GitHub repository URL inventory; most entries are unaudited.
- [`research/github_ecosystem_catalog.md`](research/github_ecosystem_catalog.md) — reviewed integration shortlist, license notes, and priorities.
- [`docs/`](docs/) — target architecture, security, workflow, data, and deployment designs.
- [`n8n/catalog-integration.workflow.json`](n8n/catalog-integration.workflow.json) — importable GitHub-catalog sync prototype; requires n8n credential setup.
- [`n8n/WORKFLOW_COMPOSER_PLAN.md`](n8n/WORKFLOW_COMPOSER_PLAN.md) — design for NVIDIA-assisted, policy-validated n8n workflow composition from approved tool adapters.
- [`src/rxai/opportunities/scoring.py`](src/rxai/opportunities/scoring.py) — deterministic opportunity prioritization heuristic (not a revenue forecast).

## Run the current tests

Python 3.11+ and Node.js are required. No network access or secrets are needed for these unit tests.

```bash
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py' -v
node --test tests/test_n8n_catalog_sync.js
```

## Safety and current limitations

- Do not install or execute a repository solely because it appears in a catalog or has many stars.
- External projects require independent maintenance, dependency, security, and license review before adoption.
- The n8n workflow uses public GitHub search and updates a configured catalog path. Configure a repository-scoped GitHub credential in n8n; the workflow has not been run against a live n8n/GitHub integration.
- Gmail, social publishing, payments, account creation, CRM, customer data, dashboards, API, database, and production deployment are not implemented.
- Any future external write action must use official APIs, least-privilege credentials, audit logging, rate/budget limits, and approval controls. No CAPTCHA or verification bypass, spam, or unapproved financial commitments.

See [`research/integration_plan.md`](research/integration_plan.md) for the staged implementation plan.

A minimal GitHub Actions test workflow runs the same local test commands on pushes and pull requests.
