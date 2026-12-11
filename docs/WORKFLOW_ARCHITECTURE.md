# Workflow Architecture

## Workflow rules

**n8n is the primary workflow orchestrator** for schedules, webhooks, task routing, reusable sub-workflows, retries, and dispatch to tools. The Rxai API remains the authority for business state, policy, approvals, idempotency, and audit. Workflows are versioned JSON, use minimal credentials, and never execute arbitrary repository code or unreviewed generated scripts.

A GitHub repository URL is not automatically an executable tool. Before n8n can use a project, it must be deliberately exposed as one of: (1) an official API connector, (2) a reviewed n8n node, (3) a registered MCP server, or (4) an isolated worker behind a typed HTTP/job interface. Each registry entry records its input/output schema, owner, credential reference, scopes, data classification, rate/cost limit, timeout, approval requirement, version, and health status. Model output may propose an adapter, but n8n only routes to allowlisted registry entries.

## Planned workflow topology

A small set of top-level n8n workflows acts as the orchestrator and invokes versioned reusable sub-workflows with `Execute Workflow`; the Rxai API remains the policy gate. A tool-registry service/table is the only source of callable tool IDs. Never have an LLM invent node types, credential names, or arbitrary URLs at runtime.

1. `00-control-and-errors`: schedule/manual entry, correlation ID, budget/rate check, structured failure path, alert and dead-letter state.
2. `10-opportunity-intake`: allowlisted sources → normalize/cite → dedupe → store as unverified evidence → calculate deterministic score → review queue.
3. `20-content-draft`: approved business brief → draft → factual/source checks → human review → official publishing adapter only after approval.
4. `30-gmail-triage`: selected label → classify → create CRM/task suggestion → draft reply → approval or safe label action.
5. `40-customer-and-sales`: authorized provider webhook → idempotent order/lead update → customer support task.
6. `50-finance-import`: read-only provider export/webhook → validate currency/duplicate/source → immutable ledger entry → report.
7. `60-metrics-review`: aggregate actual metrics separately from estimates → recommendations → approval queue.
8. `90-catalog-sync`: existing GitHub search prototype; run the tests, add rate-limit handling, and validate import/API behavior in a dedicated branch.

## Required node behavior

- Trigger nodes set workspace/business context and a unique execution ID.
- HTTP Request nodes use official endpoints, explicit timeouts, bounded retries, and provider quotas.
- Code nodes are deterministic transformations with tested input/output schemas, no secrets in output, and no arbitrary network/shell access.
- AI nodes return proposals; downstream policy nodes enforce allowed actions.
- Error workflow records redacted error, retries only transient failures, and routes permanent failures to human review.
- All write nodes require a current approval token bound to the exact action payload and expire by default.

## Deployment policy

Export workflow JSON to `n8n/workflows/`, validate imports in a test instance, commit to a non-production branch, review diff, test with mock/sandbox credentials, and promote with rollback available. The catalog-sync JSON is the only workflow; its embedded transforms have local tests, but rate-limit/backoff and live n8n/API verification remain outstanding. The NVIDIA-assisted composer design, tool registry contract, and phased acceptance gates are documented in [`n8n/WORKFLOW_COMPOSER_PLAN.md`](../n8n/WORKFLOW_COMPOSER_PLAN.md).
