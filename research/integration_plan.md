# Integration plan

## Gate 0 — repository integrity and evidence

- Preserve the existing catalog artifacts and record source/date/limitations.
- Keep the URL inventory separate from reviewed/approved integrations.
- Keep regression tests for serialization, deduplication, defensive filtering, no-op detection, and GitHub payload construction; run an import test in the target n8n version before activation.
- Replace direct pushes to protected/default branches with a reviewable branch/PR path.

## Gate 1 — build a safe minimal business OS

1. Define domain records: Workspace, Business, Opportunity, Project, Task, Approval, Integration, RevenueEntry, ExpenseEntry, AuditEvent.
2. Add FastAPI + PostgreSQL + migrations; tests must cover ownership, state transitions, idempotency and authorization.
3. Add an approval/policy service before any external write operation. Read-only integrations are the first milestone.
4. Add a simple catalog import/search API that consumes curated lists while preserving per-source provenance and known limitations.

## Gate 2 — integrations

- GitHub: read-only repository metadata first; later create PRs only under explicit repository-scoped credentials.
- Gmail: OAuth with the smallest needed scopes; classify/label and draft first. Sending, deleting, forwarding, or financial commitments require explicit user authorization and audit events.
- n8n is the primary orchestrator: schedules, webhooks, routing, and reusable sub-workflows dispatch to registered adapters. Every write-capable adapter calls the product policy API and uses scoped credentials; no workflow may bypass the policy layer. A cataloged GitHub repository is not directly executable until it has a reviewed API/MCP/node/isolated-worker adapter.
- Publishing/e-commerce/affiliate integrations: official APIs only, per-platform compliance review, no account creation via automation unless the platform explicitly authorizes it.

## Gate 3 — business workflows

- Opportunity research uses permitted public sources and stores citations, retrieval time, uncertainty, costs, and risk. Estimated revenue is never recorded as actual revenue.
- Content creation yields drafts; factual/source checks and user approval precede publication.
- CRM contains only lawfully acquired customer data and supports access/retention controls.
- Financial reporting is read-only initially. Purchases, payouts, transfers, ad spend, and new commitments require an explicit approval and a hard budget cap.

## Gate 4 — UI, monitoring, recovery

- Dashboard for businesses, tasks, approvals, workflows, metrics, and audit logs.
- Health checks, structured logs, trace IDs, failure notifications, backups and restore drills.
- Bounded retry/backoff, dead-letter handling, rate limits, duplicate prevention, and kill switch.
- Self-improvement can propose and test changes in a branch; production workflow changes require review and rollback.

## Gate 5 — deployment

Local tests → staging with sandbox accounts → security/license review → human sign-off → limited production rollout. Never deploy, create accounts, send emails, publish content, spend money, or change external systems without the required authorization. No revenue outcome is guaranteed.

## External project review strategy

The initial catalogs contain 5,084 normalized unique repository URLs (the all-repository index also includes direct links added by subsequent documentation). A full README/source/dependency/license/security review for every entry is not feasible as a single batch and should not be claimed. A primary shortlist is documented in `research/github_ecosystem_catalog.md`; README, root/package manifests, licenses, and representative source layouts were inspected for those candidates, but full source and transitive-dependency security reviews remain outstanding. Expand only when an integration need is demonstrated. The remaining inventory stays explicitly unaudited.
