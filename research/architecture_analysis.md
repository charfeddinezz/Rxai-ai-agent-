# Architecture analysis — current baseline

## As-is

The project is a catalog-only repository plus one unexecuted n8n workflow. It is not currently a business operating system and has no runtime service, UI, database, deployment, or authentication model.

### Existing n8n flow

`Daily catalog sync` / `Run once manually` → `Build search queries` → `Search GitHub` (10 topic queries, first 100 per query) → `Merge, score and build catalog` → `Read current catalog file` → `Skip unchanged / prepare commit` → `Update catalog in GitHub`.

The topology is a useful prototype for discovery, not a production-ready orchestrator. It performs one-page GitHub searches; infers category from topic query; deduplicates by full name; calculates a signal from stars/activity/license; and updates one JSON file. It does not process the existing Markdown catalog files or install/run selected external projects.

## Material gaps

- No API/backend boundary, database, migration system, queue, tenant/business isolation, UI, authorization, audit log, or secrets manager is implemented.
- The n8n workflow has not been executed in an n8n instance; JavaScript unit tests now cover representative Code-node behavior, but credential/API integration remains unverified.
- GitHub Search API results and stars are discovery signals, not validation. Search topics and descriptions are user-controlled/untrusted metadata.
- Current security filtering is keyword-based and can both miss malicious repositories and exclude legitimate defensive work. It must not gate code execution.
- No approval queue or policy engine exists for Gmail, public publishing, payments, account creation, business commitments, or spending.
- The workflow commits directly to a configured branch when credentials are supplied; production should write to a dedicated branch and require review rather than silently changing a protected branch.
- No rate-limit coordinator, durable retry queue, dead-letter queue, monitoring, alerts, or backup/restore exists.
- No external repository code has been vendored, installed, or executed.

## Target architecture principles

1. Start with a read-only research/catalog service and explicit source provenance.
2. Use n8n as the primary workflow orchestrator, with a separate policy/domain API (projects, approvals, budgets, audit) that authorizes state-changing tools.
3. Put all external write actions behind policy checks, per-platform adapters, idempotency keys, quotas, and approval states.
4. Use PostgreSQL for durable business/task state; Redis only for ephemeral queue/cache where justified; avoid adding Qdrant until a retrieval use case is demonstrated.
5. Keep model/provider access behind a server-side model-router interface and never expose secrets to browser or agent prompts.
6. Treat model output and repository README/content as untrusted input. Tools are allowlisted and run in sandboxed environments.
7. Introduce one business/workspace at a time; do not allow unbounded agent spawning or automatic financial commitments.
8. Deploy behind human-approved configuration, with rollback and observability.

## Proposed initial deployment shape

- `apps/api`: FastAPI application for catalog, task, project, approval, and audit APIs.
- `apps/web`: dashboard only after API/domain contracts exist.
- `services/worker`: bounded task processing dispatched by n8n; the Rxai API remains the policy authority.
- PostgreSQL: source of truth; Redis/queue added only when needed.
- n8n: importable workflows with scoped credentials and no unrestricted Code-node access.
- OpenTelemetry-compatible traces and structured logs; secret values redacted.
- Docker Compose for local development, plus health checks and documented backups.

A deterministic, evidence-aware opportunity-scoring primitive is now implemented and unit-tested in `src/rxai/opportunities/scoring.py`. The API, database schema, queue, dashboard, Gmail integration, finance/reporting pipeline, and deployment described above remain target design only; the system has not been deployed or load-tested.
