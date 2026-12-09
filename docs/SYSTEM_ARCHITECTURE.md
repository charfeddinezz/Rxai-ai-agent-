# Rxai System Architecture (target, not yet implemented)

## Goals and non-goals

Build a modular, auditable business-operations system that assists with permitted market research, project tracking, content drafts, customer records, and reporting. It is not an unrestricted money-making bot. Revenue is uncertain. It must not bypass platform verification, scrape against terms, send spam, make financial commitments, or create accounts without platform-supported authorization.

## Logical components

```text
Web dashboard (future)
       │ authenticated API
FastAPI control plane ── PostgreSQL (system of record)
       │                         │
       ├─ policy / approvals ────┤ audit events + outbox
       ├─ bounded task service   └─ business/project/opportunity data
       │
       ├─ worker queue (future; PostgreSQL-backed first)
       ├─ n8n (external integrations, scoped credentials)
       ├─ model adapter (optional, provider allowlist + budget)
       └─ external services (official APIs only)
```

## Modules

- **Workspace and identity:** user, workspace, role, and business isolation.
- **Business registry:** objective, market, revenue model, policy profile, status.
- **Opportunity research:** sourced observations and estimates, never conflated with actual revenue.
- **Projects/tasks:** state machine, dependencies, idempotency, deadlines, bounded retry.
- **Approvals/policy:** authorize external writes, spending, publishing, and sensitive email actions.
- **Integrations:** OAuth/API clients with least-privilege scopes and provider-specific rate limits.
- **Content and CRM:** drafts, consent/provenance, customer conversations, retention/deletion.
- **Finance:** initially read-only ledger/reporting; no transfer, purchase, withdrawal, or new commitment APIs.
- **Audit/observability:** structured, redacted event trail and execution traces.
- **n8n:** orchestration only; authorization is enforced by the API and never delegated to model instructions.

## First release boundary

Read-only catalog/opportunity intake, manual task tracking, a business/project API, and an approval queue. Gmail begins with a dedicated label and draft-only responses. Content begins in draft state. No autonomous account creation, payments, outbound bulk email, or production publishing. Expand only after tests and explicit authorization.

## Data flow

1. A scheduler or user action creates an idempotent task.
2. An allowlisted connector retrieves permitted data and records source URL, retrieval timestamp, and license/terms notes.
3. Normalization and deterministic validation run before an optional model call.
4. Model output is untrusted and stored as a draft with provenance.
5. Policy evaluates action, owner, scope, rate/budget limits, and approval state.
6. An approved integration call executes once with an idempotency key.
7. Result, costs, errors, and actor are recorded in the audit log.

## Reliability and scaling

Start as a modular monolith with PostgreSQL and a separate n8n service. Add a queue (Redis or a managed queue) only when measured throughput requires it. Use transactional outbox for durable external work, bounded exponential backoff, dead-letter states, health checks, backups, restore drills, and no-op detection. Scale workers horizontally only after idempotency and tenant isolation are tested.

## Current status

The repository contains markdown catalogs, a bootstrap JSON document, ZIP, an n8n GitHub-catalog prototype, a pure-Python opportunity-scoring primitive, and unit tests. There is no API, database, dashboard, Gmail integration, finance connector, or deployment. The target architecture has not been deployed or load-tested.
