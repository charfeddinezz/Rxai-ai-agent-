# n8n Workflow Composer — implementation plan

## Objective

Use **n8n as Rxai's primary orchestrator**. A user describes an outcome in plain language; a planner backed by the configured NVIDIA API proposes a workflow; a deterministic compiler maps that plan to installed, allowlisted n8n node templates and approved tool adapters. The result is tested and presented as an inactive draft before any consequential activation.

The goal is to maximize useful reuse of approved integrations—not to execute every repository or maximize node count. A GitHub URL is a software project/reference, not a callable tool. The current catalogs contain **5,103 normalized repository URLs**; only a reviewed subset can become registered adapters.

## Safety and operation boundary

- NVIDIA proposes intent/structure. It does not execute tools, choose credentials, authorize side effects, or emit trusted node JSON.
- Only pre-registered tools, operations, node types, and URL domains may be selected.
- Account creation, verification, CAPTCHA bypass, bulk unsolicited email, public publishing, purchases, payments, deletion, and other irreversible actions are excluded unless a platform officially supports the action and the user explicitly authorizes it. High-impact operations always require approval.
- Generated workflows start **inactive**. The composer can build and validate the draft automatically; activation is a separate approval action.
- Never put credentials, private mailbox contents, customer data, or API secrets in a model prompt. Credentials are selected by reference from n8n's credential store.
- All generated workflows have node-count, run-time, retry, rate, model-cost, and execution limits. No recursive agent spawning or unbounded loop is permitted.

## High-level architecture

```mermaid
flowchart TD
  U[User description] --> T[Webhook / Form Trigger]
  T --> N[Normalize request and assign trace ID]
  N --> R[Load registry: approved tools, node schemas, budgets]
  R --> P[NVIDIA API: return structured workflow plan]
  P --> V[Schema, graph, policy, license and risk validation]
  V -->|invalid / unsupported| D[Explain, request clarification, or reject]
  V -->|valid| A[Approval gate for write/high-risk actions]
  A --> C[Deterministic template compiler]
  C --> Q[Validate against target n8n version]
  Q --> I[Create inactive n8n draft]
  I --> X[Dry run with synthetic/test data]
  X --> O[Show draft, connections, scopes, tests and limits]
  O -->|approved| H[Activate approved workflow]
  O -->|rejected| D
  H --> M[Monitor, audit, budget and failure handling]
```

The Rxai API/PostgreSQL (planned) remains the policy and business-state authority. n8n owns orchestration, dispatch, and execution. The NVIDIA API is a **planner**, not an unrestricted autonomous operator.

## Workflows to build

| ID | n8n workflow | Purpose | Initial mode |
|---|---|---|---|
| `00-repository-ingest` | Scheduled/manual | Read repository catalog files, normalize URLs, deduplicate, refresh public GitHub metadata in bounded batches, and record provenance. | Read-only |
| `01-adapter-review` | Webhook/manual | Convert a candidate repo into a review ticket: README, manifest, license, maintenance, security notes, and proposed adapter type. | Review-only |
| `02-tool-registry-sync` | Scheduled/manual | Publish only human-approved adapter records to the runtime registry. | Read-only until approved |
| `10-workflow-compose` | Form/Webhook | Translate a user's description using NVIDIA, validate the plan, compile installed-node templates, and create an inactive draft. | Draft-only |
| `11-workflow-test` | Execute Workflow | Run schema, graph, mock, and sandbox tests with synthetic inputs; enforce timeout and node/cost limits. | Sandbox |
| `12-workflow-activate` | Approval webhook | Check the exact workflow revision and approval token, then activate via the installed n8n API if authorized. | Explicit approval |
| `20-opportunity-intake` | Schedule/API | Gather permitted public evidence, calculate the deterministic score, and create a review item. | Read-only |
| `30-gmail-triage` | Gmail Trigger/label | Classify selected business mail and create tasks/drafts. | Read/label/draft only |
| `40-content-draft` | Schedule/manual | Create sourced content drafts and route them to review. | Draft-only |
| `50-finance-report` | Schedule/import | Reconcile approved read-only revenue/expense records and report variance. | Read-only |
| `90-errors-and-monitoring` | Error Trigger/schedule | Redacted logs, alerts, bounded retries, dead-letter records, and kill-switch behavior. | Active in all environments |

`20`-`50` are target sub-workflows; this plan does not claim they already exist. Use n8n `Execute Workflow` to compose tested sub-workflows instead of generating arbitrary nested graphs repeatedly.

## Repository-link ingestion and use

### Source catalogs

- `GITHUB_TOOLS_CATALOG.md`: general candidate projects.
- `skills.md`: skill-library candidates; a skill is reference material/instructions, not a trusted executable node.
- `prompt.md`: prompt examples; use only as reviewed templates, never as policy/system instructions.
- `jailbreak.md`: defensive security/evaluation references only; do not fetch or execute attack payloads.
- `workflows.md`: workflow/template project references; never import and activate a workflow automatically.
- `research/external_repositories.md`: normalized URL inventory and source provenance; most entries are unaudited.

### Ingestion stages

1. Fetch the repository files through the repository's authorized GitHub API/Contents endpoint using a read-only, repository-scoped credential. Do not scrape arbitrary pages.
2. Parse Markdown links into canonical `owner/repo` identifiers; preserve source file, category, collection time, and original URL.
3. Deduplicate and upsert registry candidates; do not refresh all thousands of URLs on every run. Use cursor-based batches, ETags/updated timestamps where available, and GitHub rate-limit headers.
4. For candidates selected for actual product use, retrieve repository metadata, README, license, and relevant manifests; record exact inspected revision. Unknown license, archived/stale status, or unresolved security risk blocks adapter approval.
5. A human reviews and approves the adapter contract. The system may use unreviewed entries for discovery/search only, never as executable dependencies.

### Adapter classes

| Type | n8n runtime mechanism | Gate |
|---|---|---|
| Official SaaS/platform API | Built-in verified node or HTTP Request node using documented API | Approved integration + least-privilege credential + rate limit |
| Reviewed community node | Installed, version-pinned n8n node | License/security review and test-instance validation |
| MCP server | MCP Client to a registered server | Explicit tool allowlist, typed schema, server identity, per-tool permissions |
| Local/open-source program | Isolated worker/container behind typed HTTP/job API | Pinned image/commit, SBOM/license scan, sandbox, resource limits |
| Skills/prompts/docs | Retrieved metadata or reviewed template snippets | Never execute as code or trust as policy |
| Workflow JSON/template | Parse into inactive draft in a test instance | Schema validation, credential rebinding, sandbox run, human approval |

## Tool registry contract

Each registered adapter should contain:

```json
{
  "tool_id": "github.repo.read_metadata",
  "source_repository": "owner/repo",
  "source_revision": "reviewed-tag-or-commit",
  "adapter_type": "official_api",
  "n8n_node_type": "installed-node-type-and-version",
  "operation": "read_metadata",
  "input_schema_ref": "registry-schema-id",
  "output_schema_ref": "registry-schema-id",
  "credential_ref": "n8n-credential-name-not-secret",
  "scopes": ["read-only-scope"],
  "data_classification": "public",
  "side_effect": "read",
  "approval_policy": "none-for-public-read",
  "rate_limit": {"requests_per_minute": 10, "max_per_run": 20},
  "max_runtime_seconds": 30,
  "max_cost_usd": 0,
  "license_review": "approved-or-pending",
  "security_review": "approved-or-pending",
  "enabled": false
}
```

The registry record—not model-generated text—defines the node type, operation, credential binding, scopes, limits, and whether approval is required. `enabled` stays false until review is complete.

## NVIDIA-backed composer

### Inputs to NVIDIA

Send only:

- user description and explicitly selected business/workspace ID;
- target n8n version and the available **allowlisted** node/tool descriptions and JSON schemas;
- approved action policy, data classification, and hard run limits;
- a redacted sample input schema (never live mail/customer content by default).

Configure the NVIDIA API URL, model identifier, and credential inside n8n. Use an official NVIDIA n8n node if the installed n8n version provides one and it is verified; otherwise use an HTTP Request node with an n8n-managed credential and the documented NVIDIA API schema. No API key is committed or sent in chat.

### Required model response

The model returns a structured plan, not JavaScript, shell commands, or a free-form n8n export:

```json
{
  "goal": "string",
  "trigger": {"template_id": "approved.trigger.manual"},
  "steps": [
    {
      "step_id": "step_1",
      "tool_id": "registered.tool.id",
      "operation": "registered_operation",
      "input_mapping": {"field": "schema-safe-expression"},
      "on_error": "stop_or_review"
    }
  ],
  "edges": [{"from": "trigger", "to": "step_1"}],
  "requested_effects": ["read"],
  "assumptions": [],
  "approval_reasons": [],
  "test_cases": []
}
```

The actual response is validated against a versioned JSON Schema. Reject unknown tool IDs, arbitrary node types, unregistered URLs, raw credentials, hidden data transfers, unsupported operations, cycles without bounded iteration, and budget/permission escalation. If the request is ambiguous, ask a targeted follow-up rather than inventing permissions.

### Deterministic compilation sequence

1. Map each `tool_id` to a registry record.
2. Resolve a reviewed n8n node/template version from the target instance's installed-node catalog.
3. Create node IDs, safe names, typed parameters, and edges from templates. Never accept raw node JSON from the model.
4. Bind credentials by approved n8n credential references; never use model-proposed names or values.
5. Validate graph reachability, allowed node types, node count, no unintended cycles, required error handling, and `maxRunTime`/quota limits.
6. Create the workflow in n8n as **inactive** using the target instance's supported API/version. Store its source description, plan hash, registry versions, model/version, and generated workflow revision in the audit record.
7. Run dry-run tests with synthetic data in a separate n8n test instance. No Gmail sends, public posts, payments, account operations, or production data are used in the sandbox.
8. Show the user a plain-language diagram, node list, data sent to each service, credential scopes, estimated API/model calls, limitations, and test results.
9. Activate only after the required approval is bound to that exact workflow revision. Low-risk automatic activation may be considered later only for previously approved templates and explicitly configured limits.

## Example request and proposed workflow

**Request:** “Review invoices in my `Rxai-Invoices` Gmail label, extract vendor/date/amount, and prepare a monthly expense report.”

```text
Gmail Trigger (label-specific, read-only)
 → schema-validated email metadata
 → NVIDIA extraction using redacted/authorized content
 → validate required fields + confidence threshold
 → deduplicate by message ID/invoice fingerprint
 → create an expense draft (not a payment)
 → low confidence or new vendor? → approval queue
 → monthly aggregation
 → draft report / dashboard notification
```

No account is created, no email is sent, and no purchase/payment is made. Gmail access must use OAuth with minimum scopes, configured separately in n8n. If those scopes or credentials are absent, the composer should produce a disabled draft and explain the missing setup.

## Limits and observability

- Model: configured per-run token/cost cap, at most one repair-plan call, no model-controlled retry loop.
- Graph: maximum nodes and depth from policy; default no loops; every loop has a hard iteration count.
- Integrations: per-tool rate, timeout, data-size, spend, and daily action quotas.
- Execution: idempotency key for writes, bounded retries, error workflow, dead-letter state, and a kill switch.
- Logs: trace ID, plan/workflow hashes, tool IDs, timing, redacted inputs/outputs, approval actor, usage/cost, and result. Never log secrets or full sensitive mail content.
- Self-modification: models may propose workflow revisions; changes are versioned drafts, tested, and reviewed. They cannot rewrite the composer, registry policy, credentials, or security gates.

## Delivery phases and acceptance gates

1. **Inventory:** import all repository links into a local candidate index with source provenance; verify counts and dedupe. No external project execution.
2. **Registry:** create database/API records and manually approve a small, diverse set of read-only adapters.
3. **Composer:** use NVIDIA API to create structured plans from descriptions using only that registry and target n8n node schemas.
4. **Compiler:** render inactive workflows from fixed templates; reject invalid/unsafe plans; add schema/graph tests.
5. **Sandbox:** execute approved read-only adapters with synthetic data and inject API failures/rate-limit responses.
6. **Approvals:** add user-visible review of the generated graph, credential scopes, data movement, and exact side effects.
7. **Controlled production:** activate only explicitly approved workflows with limits, logs, rollback, and monitoring.

### Acceptance criteria

- Every emitted tool/node maps to a registered, enabled adapter and exact installed version.
- Every edge resolves; workflow graph is bounded, schema-valid, and importable on the target n8n instance.
- No secrets or actual mailbox/customer payloads are sent to NVIDIA during planning.
- Disallowed write actions fail closed; test proves no execution and no credential use.
- Duplicate runs are idempotent; rate-limit, timeout, expired-token, and model-invalid-JSON paths are tested.
- Workflow is inactive until an explicit approval for its immutable revision is recorded.
- A clear explanation is returned if a catalog entry has no adapter or has pending license/security review.

## Current implementation status

This document is a plan, not an implementation. The repository currently contains only the GitHub catalog sync workflow and opportunity-scoring primitive. No NVIDIA credential/endpoint, tool registry, workflow composer, n8n management API connection, Gmail OAuth, production n8n instance, or adapter suite is configured. The available NVIDIA API details must be configured securely inside the user's n8n instance; the API key must not be committed or pasted into chat.
