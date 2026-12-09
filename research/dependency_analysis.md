# Dependency analysis — current baseline

## Existing dependencies

The repository now contains a minimal `pyproject.toml` for a Python package with no runtime dependencies and a standard-library opportunity scoring module. There is no lockfile, backend framework, database driver/ORM, migration system, Dockerfile, or installed application package. The existing n8n workflow runs externally and calls the GitHub API over HTTPS. Unit tests use Python `unittest` and Node’s built-in test runner. A GitHub Actions test job references checkout/setup actions pinned to full commit SHAs; there are no application runtime dependencies yet. The `pyproject.toml` build backend requires setuptools when building/installing the package.

## Risk observations

- No pinned n8n version or compatibility test exists. Workflow node versions and credential types can change across n8n releases.
- The n8n HTTP Header Auth credential must be configured by the operator and scoped to repository Contents read/write; no token is stored in Git.
- GitHub Search requests are anonymous and can be rate limited. Ten searches per run are presently defined; search topics are not an authoritative taxonomy.
- Cataloged repositories are not dependencies. Do not install or import them solely because a confidence label or star count is high.
- No SBOM, license scanner, vulnerability scanner, dependency pinning, or update policy exists yet.

## Proposed first runtime stack (not yet integrated)

- Python 3.12 + FastAPI/Pydantic for a small API; pin exact compatible versions in a lockfile after tests.
- PostgreSQL 16 for durable state; Alembic for schema migrations.
- pytest/HTTPX or standard-library tests for API tests; Ruff and mypy can be added when the API starts.
- Docker Compose for local development, with non-root containers and health checks.
- n8n kept as a separate external service with exported workflows.

Do not add Qdrant, Redis, multi-agent frameworks, or frontend dependencies until a tested product requirement needs them. License and transitive dependency review is required before each adoption.
