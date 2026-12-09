# Repository inventory

- Branch: `arena/635d1f30-rxai-ai-agent` (active).
- HEAD: `4f94ca9c28cc149a7d7165698a1d58ef499e45ad`.
- Base (`main`): `67507d6bbc24e06ea22688e254e14aa887469ee1`.
- Existing pull request: [#1](https://github.com/charfeddinezz/Rxai-ai-agent-/pull/1).
- Working-tree status at inspection: `## arena/635d1f30-rxai-ai-agent`.
- Inspection scope at start of this task: every then-existing tracked/text file, ZIP manifest, workflow topology, and catalog URL inventory. The table is a historical baseline; documentation, tests, and an initial scoring primitive have since been added.

## Files inspected

| Path | Lines | Bytes | Type |
|---|---:|---:|---|
| `GITHUB_TOOLS_CATALOG.md` | 1139 | 242,216 | .md |
| `README.md` | 1 | 16 | .md |
| `data/auto-integrated-catalog.json` | 14 | 381 | .json |
| `jailbreak.md` | 1326 | 398,702 | .md |
| `n8n/README.md` | 20 | 2,331 | .md |
| `n8n/catalog-integration.workflow.json` | 318 | 12,705 | .json |
| `prompt.md` | 1011 | 282,796 | .md |
| `skills.md` | 1011 | 281,120 | .md |
| `workflows.md` | 1018 | 299,313 | .md |

## Repository contents and baseline

- The repository currently consists of five large GitHub-link catalogs, one n8n workflow export and its setup notes, an empty bootstrap JSON file, a ZIP bundle, and a one-line README.
- There are no application source files, backend, API, database schema/migrations, frontend, Docker/Compose files, environment example, deployment scripts, test suite, CI workflow, or agent definitions.
- `README.md` is only the title `# Rxai-ai-agent-`; it does not explain setup, product scope, licensing, or tests.
- `n8n/catalog-integration.workflow.json` contains 8 nodes: two triggers, GitHub search, three Code nodes, and two GitHub Contents API calls.
- `data/auto-integrated-catalog.json` is an empty bootstrap document; the ZIP contains 8 deliverable files and is a duplicate distribution artifact, not a runtime dependency.
- Catalog sizes observed: `GITHUB_TOOLS_CATALOG.md` 1,000 repo rows; `skills.md` 1,000; `prompt.md` 1,000; `jailbreak.md` 1,313 defensive-scope rows plus discovery links; `workflows.md` 1,000. The catalogs are discovery lists, not audited integrations.

## URL extraction

- Distinct canonical GitHub owner/repository URLs: **5,084**.
- Distinct literal GitHub URLs found in text files (includes search links and paths): **5,089**.
- Other external URLs found in text files: **34**.
- Every direct GitHub repository link and its source file is indexed in `research/external_repositories.md`. Entries are **inventory-only and not marked audited**.
- URLs embedded in the ZIP duplicate the corresponding text files and are not counted a second time.

## Findings and follow-up

- The n8n serializer was checked by executing the extracted Code-node transform with fixture inputs. It emits valid JSON; tests now cover serialization, deduplication, defensive filtering, and the no-op/update path.
- The current search is topic-based and limited to the first 100 results per query; it does not read the existing Markdown catalogs, does not inspect repository source files, and its string-based security filter is not a security review.
- The GitHub write credential and one-time n8n setup are not configured in this repository; the workflow has not been executed against GitHub, and no production deployment is present.

## Verification performed

- Parsed n8n workflow and bootstrap JSON successfully.
- After the baseline snapshot, added `src/rxai/opportunities/scoring.py` and 7 standard-library unit tests; Python tests pass.
- Parsed JavaScript syntax in the Code nodes and added executable Node tests that run the Code-node logic with representative fixtures.
- ZIP archive integrity check passed and its manifest was enumerated.
- n8n Code-node regression tests now pass under Node’s built-in test runner; live n8n/GitHub credential integration remains unverified.


## Work completed after the initial snapshot

- Added research inventories and a 29-project integration shortlist based on repository metadata, README, selected manifests/licenses, and representative source layout checks.
- Added target architecture documents under `docs/`.
- Added a deterministic opportunity-scoring primitive and Python/Node regression tests. This is a narrow foundation, not the complete business system.

## Files added during this implementation pass

- `.gitignore`, `pyproject.toml`, and `.github/workflows/tests.yml`.
- Six target architecture documents under `docs/`.
- Five research documents under `research/`, including a 5,103-repository URL index and reviewed shortlist.
- `src/rxai/opportunities/scoring.py` and package initializers.
- `tests/test_opportunity_scoring.py` and `tests/test_n8n_catalog_sync.js`.
- Root `README.md` and n8n setup/test notes updated to describe real status and limitations.
