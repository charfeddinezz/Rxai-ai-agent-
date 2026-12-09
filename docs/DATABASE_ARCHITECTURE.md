# Database Architecture

## First-store decision

PostgreSQL is the initial source of truth. Do not add Redis, Qdrant, or a second CRM database in the first release. Use migrations (SQLAlchemy + Alembic is the reviewed candidate); test upgrades and restore procedures.

## Core entities

- `users`, `workspaces`, `workspace_memberships`
- `businesses` (workspace-scoped configuration, objective, status, risk profile)
- `opportunities` and `opportunity_evidence` (source URL, observed_at, dimensions, estimator/version; estimated values remain estimates)
- `projects`, `tasks`, `task_dependencies`, `task_attempts`
- `approvals` (actor, exact action/payload hash, scope, expiry, decision)
- `integrations` (provider, encrypted credential reference, granted scopes, status; secret itself held outside DB)
- `customers`, `conversations`, `content_drafts` (consent/provenance/retention metadata)
- `ledger_entries` (actual revenue/expense/refund, currency, source transaction ID, imported/verified status)
- `audit_events`, `outbox_events`

## Data rules

Every business-owned row has `workspace_id` and, when applicable, `business_id`; foreign keys include tenant scope where practical. Enforce row-level security or equivalent API authorization. Use unique constraints for idempotency keys and source transaction IDs. Use `NUMERIC`/integer minor units for money, explicit ISO currency, UTC timestamps, and immutable audit/ledger records with correcting entries instead of destructive edits.

## Privacy and retention

Store only required data. Encrypt backups and sensitive fields where applicable. Do not store Gmail OAuth tokens as ordinary text; use a secret manager and store only a reference. Define retention and deletion for mail-derived text, customer data, model traces, and backups. No customer data enters external model providers unless the integration policy explicitly allows it.

## Not implemented

The repository currently has no database code, schema, migrations, or runtime. This document is a target schema outline; detailed migrations require an approved first-release scope.
