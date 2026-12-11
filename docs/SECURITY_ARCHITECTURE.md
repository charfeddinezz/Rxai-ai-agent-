# Security Architecture

## Threat model

Protect Gmail/customer data, OAuth/API secrets, business records, generated content, and external accounts from prompt injection, credential theft, unauthorized writes, cross-tenant access, supply-chain attacks, and accidental spend/publication. Treat web pages, email bodies, repository README files, search results, and model outputs as untrusted data—not instructions.

## Required controls

- Authentication and workspace/business authorization on every API route; deny by default.
- OAuth with minimum scopes, per-integration identity, revocation and rotation. Never request Gmail password or embed access tokens in prompts, files, URLs, or source control.
- Secret manager for production credentials; environment variables only for local development and never committed.
- Policy gateway for every external write: explicit tool allowlist, action schema, rate limits, cost/spend caps, idempotency, approval state, and audit event.
- Human approval for first-time publishing, customer-facing communications outside approved templates, account changes, purchases, money transfers, withdrawals, refunds outside policy, and irreversible actions.
- Output escaping, URL allowlists, SSRF protection, MIME/type limits, timeouts, and sandboxing for files/browser tasks.
- Model prompt-injection isolation: retrieved content cannot modify system policy or authorize tools. No arbitrary shell/code execution by agent-generated code.
- Dependency/license review, pinned versions/lockfiles, secret scanning, vulnerability scanning, container non-root users, and SBOM before production.
- Redacted structured logs, access reviews, encrypted backups, restore tests, incident/kill-switch runbook.

## Gmail policy

Start with the narrowest read/label scopes and one user-selected label. Auto-labeling is reversible. Replies are drafts by default. Enable automatic sending only for a separately approved, narrow template and recipient allowlist, with daily caps and a disable switch. No cold bulk outreach, credential harvesting, or sending on behalf of the user without consent.

## Financial policy

The initial finance subsystem is read-only. Never store bank credentials or card details. Purchases, transfers, subscriptions, ad spend, refunds, and commitments need explicit scoped approval and a hard cap; deny if approval is missing or expired.

## Platform policy

Use official APIs and supported onboarding. Do not bypass CAPTCHA, identity/age checks, rate limits, or account-creation controls. If an integration does not authorize automation, it remains manual.

## Current gap

No runtime auth, OAuth, secrets management, audit logging, dependency scanning, or production controls are implemented yet. The n8n workflow needs credential setup, a real import/API integration test, and isolated-branch verification before activation.
