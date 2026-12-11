# Agent Architecture

## Principle

Use deterministic services and ordinary code for business rules. A model may classify, summarize, or draft; it does not own permissions, execute arbitrary code, approve itself, or decide to spend money. No unbounded recursion or dynamic agent spawning.

## Bounded execution state machine

```text
queued → leased → running → needs_approval → approved → executing → succeeded
                              │                       └→ rejected
                              ├→ retry_wait → running
                              ├→ failed
                              └→ cancelled
```

Each task carries `workspace_id`, `business_id`, `task_type`, schema-validated input, allowed tools, max attempts, timeout, token/cost budget, idempotency key, and creation actor. n8n coordinates each task and invokes only registered tool adapters. A worker can only call registered tools allowed by policy; any state-changing adapter must receive a policy decision/approval token from the Rxai API.

## Roles (templates, not autonomous identities)

- Research analyst: retrieves from allowlisted sources and attaches citations.
- Opportunity scorer: applies transparent deterministic weights to recorded evidence.
- Content drafter/editor: creates and revises drafts; cannot publish.
- Email classifier: labels a dedicated business inbox; draft-only by default.
- Finance reporter: reads ledger/imported statements and computes reports; no banking write scopes.
- Orchestrator: creates bounded task graphs from approved templates; cannot edit its own policy.

## Model routing

A server-side adapter selects from an explicit provider/model allowlist based on task class, privacy classification, context limit, and per-workspace budget. Secrets remain server-side. Record provider/model, prompt/version hash, usage/cost if available, latency, and result provenance. Fallback is bounded and must not silently change data residency or cost class.

## Memory and context

Persist business facts as typed records with source, confidence, timestamp, owner, retention, and correction history. Do not treat chat history or generated content as ground truth. Begin with PostgreSQL and indexed structured data; do not add a vector store until retrieval quality is demonstrated. Support deletion/retention policy and tenant-scoped retrieval.

## Evaluation and guardrails

Validate inputs/outputs against schemas; redact PII/secrets; check source citations; run task-specific evaluation; reject unsupported financial claims. Tool calls require policy authorization outside the LLM. Repeated failures stop at the configured retry/budget limit and alert an operator.
