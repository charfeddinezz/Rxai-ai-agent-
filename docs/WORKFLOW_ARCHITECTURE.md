# Workflow Architecture

## Workflow rules

n8n coordinates integrations; the Rxai API owns business state, policy, approvals, idempotency, and audit. Workflows are versioned JSON, use minimal credentials, and never execute arbitrary repository code or unreviewed generated scripts.

## Planned workflows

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

Export workflow JSON to `n8n/workflows/`, validate imports in a test instance, commit to a non-production branch, review diff, test with mock/sandbox credentials, and promote with rollback available. The catalog-sync JSON is the only workflow; its embedded transforms have local tests, but rate-limit/backoff and live n8n/API verification remain outstanding.
