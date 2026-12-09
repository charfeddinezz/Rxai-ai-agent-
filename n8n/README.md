# n8n: Intelligent Catalog Integration

Import `catalog-integration.workflow.json` into n8n. The workflow searches GitHub once per day, merges results from the repository's skills, prompt, workflow, security, and general-tool categories, deduplicates repositories, calculates a transparent activity/popularity signal, and updates `data/auto-integrated-catalog.json` on the configured GitHub branch. It skips no-op commits and has a manual trigger for testing.

## One-time setup

1. Import the workflow into your n8n instance.
2. Open **Build search queries** and confirm the `target` values (`owner`, `repo`, `branch`, `path`). The defaults point to this repository and the active Arena branch; change the branch if you want another destination.
3. Create an n8n **HTTP Header Auth** credential. Set the header name to `Authorization` and the value to `Bearer <your GitHub fine-grained token>`. Do not paste tokens into workflow nodes or commit them.
4. Attach that credential to **Read current catalog file** and **Update catalog in GitHub**.
5. Give the token access only to this repository, with **Contents: Read and write**. The workflow updates the existing `data/auto-integrated-catalog.json` file; that bootstrap file must exist on the target branch.
6. Save, execute **Run once manually**, inspect the result in GitHub, then activate the workflow for daily runs.

Public GitHub search is limited to the first 100 star-sorted results per query. The workflow uses ten queries per run and may be affected by API limits, repository-topic quality, or outages. It updates a single merged JSON snapshot rather than replacing the manually curated Markdown catalogs.

## Safety and trust

The security category is limited to repository metadata and filters for defensive signals; the workflow never fetches, generates, or executes jailbreak payloads. Security-related matches should still be reviewed before use. The `confidence` field is only an indicator based on stars, recent activity, and license metadata—not a security audit, quality guarantee, or endorsement. Do not automatically install or execute discovered repositories/workflows.

“Fully automatic” applies only after the one-time credential/branch setup. GitHub credentials, rate limits, search relevance, and security review cannot be automated away reliably.

## Local tests

From the repository root, run `node --test tests/test_n8n_catalog_sync.js`. These tests exercise the embedded Code-node transforms with mock GitHub responses; they do not replace a real n8n import/API integration test.
