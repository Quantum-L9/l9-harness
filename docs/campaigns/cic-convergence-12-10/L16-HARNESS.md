# L16-HARNESS — converge the open bot PR backlog in l9-harness

Campaign: `cic-convergence-12-10` (closure). Lane repository: `Quantum-L9/l9-harness`. Base: `main`.

Brief-SHA256: UNVERIFIED — the coordinator holds the digest of the brief as issued; the builder
received the brief as transcript text, not as bytes it can hash faithfully.

## Objective

Converge every open bot pull request in this repository:

| PR | Bot | Proposes |
|---|---|---|
| #31 | dependabot | uv `python-minor-patch`: ruff 0.16.6 → 0.17.6, pytest 9.1.1 → 9.2.0 |
| #32 | l9-governance-seeder | restore drifted org-managed `.github/CODEOWNERS`, `.github/dependabot.yml`, `.github/pull_request_template.md` |
| #34 | dependabot | `actions/checkout` 4.4.0 → 7.0.1 |
| #35 | dependabot | `actions/setup-python` 6.3.0 → 7.1.0 |
| #36 | dependabot | `astral-sh/setup-uv` 6.8.0 → 10.4.0 |
| #37 | dependabot | `actions/upload-artifact` 4.6.2 → 7.0.2 |
| #38 | dependabot | `actions/dependency-review-action` 4.9.0 → 5.0.1 |

Each ends either ready to merge (green at its live head, clean, not behind `main`) or closed
with a comment naming its successor and the preserved branch. Non-bot pull requests are never
closed. Afterwards `main` is verified green under organization CI.

## Write paths

- the branches of the listed pull requests, through the REST `update-branch` route only;
- minimal fixes for defects that red checks on those pull requests demonstrate, in one lane PR;
- this file.

## Non-goals

New features; dependency changes beyond what the bot pull requests propose; other repositories.

## Root cause of the shared red checks

Every listed pull request failed `validate` (`ci.yml`) and `Analyze (central Core)`
(`org-ci.yml`, phase `make validate`) with the same two findings:

- `V-META-002` tracked-file integrity: `content drifted` on the files the pull request changed;
- `V-RELEASE-003` source identity: `tree-digest`, `file-records`.

The repository binds its own tree: `distribution/source-identity.json`, the tracked-file index,
`FILETREE.md` and `MANIFEST.md` are generated from the file set and its content. A bot changes a
tracked file but never runs the generators, so no bot branch can pass `validate` on its own. That
is the repository working as designed. The defect is that the generated inventories are missing,
and the fix is to regenerate them (README "Validate" ladder). Nothing is to be weakened.

## Acceptance

- A table `repo#pr | head | disposition | evidence` covering all seven pull requests.
- `main` green under organization CI after the merges (run ids), or the red check routed to its
  owner.
- No test skipped or weakened, no baseline reset; Core-owned failures routed, not worked around.
