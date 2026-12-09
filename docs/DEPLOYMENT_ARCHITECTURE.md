# Deployment Architecture

## Environments

- **Local:** Docker Compose for API, PostgreSQL, migrations, and optional n8n. Use fake/sandbox credentials and synthetic data.
- **Staging:** isolated database, test OAuth apps, n8n test instance, feature flags off for all external writes.
- **Production (future):** TLS reverse proxy, private database network, non-root containers, pinned images, resource limits, backups, monitoring, and separated secret management.

## Planned services

`api` (FastAPI), `postgres`, optional `worker`, optional external/self-hosted `n8n`, and later dashboard/observability. Add Redis only with a measured queue/cache need. Each service has health/readiness checks, restart policy, resource caps, and explicit network access.

## Configuration and secrets

`.env.example` documents names only. Real `.env` is ignored and never committed. Production secrets live in a secret manager; rotate and revoke OAuth tokens. Pin runtime versions and container image digests. Do not deploy with default passwords or broad provider tokens.

## Operational safeguards

- Database backup + restore drill and migration rollback plan.
- Error rate, task backlog, provider rate-limit, model cost, and authorization-denial alerts.
- Daily budget/operation caps, manual kill switch, and feature flags defaulting to read-only.
- Logs exclude tokens, message bodies, payment data, and unnecessary PII.
- Deployment starts in read-only mode; outbound email, public publishing, and financial writes remain disabled until separately approved.

## Status

No Docker Compose, image, backend, deploy script, monitor, or backup script currently exists. This is a design target, not an available deployment.
