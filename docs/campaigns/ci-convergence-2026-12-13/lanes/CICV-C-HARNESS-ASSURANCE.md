# CICV-C: Harness and Assurance (CI-CONVERGENCE-2026-12-13)

Lane C of the CI Convergence campaign. Write scope: `Quantum-L9/l9-harness`
and `Quantum-L9/l9-assurance`. Harness never decides; Assurance never runs
scanners or orchestrates (each repository's `AGENTS.md`). Lane C is the
evaluator-plane owner, not a commissioned auditor; the CTO qualifies at
exact head and merges (CICV-D1, CICV-D2).

This document records evidence and status. It confers no authority, admits
nothing and promotes nothing (L9-EVIDENCE-001, L9-PROMOTION-001).

## Work items

| ID | Priority | Objective |
|---|---|---|
| C1 | P1 immediate | Qualify Harness #45: accept genuine SDK 2.1.1 observations without `producer.buildDigest` on the diagnostic path, reject a malformed present digest, keep the production authority gate and subject-mismatch rejection; hand lane A the landed pin. |
| C2 | P1 | Resolve the CodeQL finding seen on Assurance #73 at its true owner; resolve metadata and applicability seams from source owners or file exact decision packets; verify admission, replay and subject binding independently. |
| C3 | P1, after A2 | Review A2's first hosted shadow output at exact landed versions and classify each discrepancy. |

## Current-head census (2026-12-14)

| Subject | Head | Base | Checks | Threads | Mergeable |
|---|---|---|---|---|---|
| l9-harness#45 | `9300a3b4639f96d6cfa3be96535125bd1109267d` | `c0d16f4312df646f10a95c915574401e5f776af3` (= main) | 16/16 success | none | clean |
| l9-assurance#73 | `21676ebbc4b86c6a6978ead758f405ffead4073f` | `cc475c4a81ee1bf4461296c625512c7b4e3339c4` (= main) | 19/19 success | none | clean |

## C1 evidence (Harness #45)

Run in the lane session at the exact head; no helper agents.

- Diff: `src/l9_harness/observations/validate.py` still rejects a producer
  id other than `l9-ci-sdk` and a missing `producer.version`; an omitted
  `buildDigest` is accepted; a present `buildDigest` must be exactly
  `{algorithm: sha256, value: <64 lowercase hex>}`.
  `src/l9_harness/contracts/sdk.py` (production authority gate) is untouched
  and still requires `buildDigest`.
- Tests at head: `tests/unit tests/contract tests/architecture
  tests/conformance tests/replay tests/adversarial` 147 passed;
  `tests/unit/test_sdk_observation_compatibility.py` 23 passed;
  `tests/integration tests/property` 6 passed. `ruff format --check`,
  `ruff check`, `mypy src/l9_harness` clean.
- Generated inventories: `scripts/verify_generated.py` regenerated
  `distribution/source-identity.json`, `docs/requirements/tracked-files.yaml`,
  `MANIFEST.md`, `FILETREE.md` and `fixtures/manifest.json`, all
  byte-identical to the committed files.
- Pre-fix negative control: base `validate.py` and base `fixtures/sdk/valid`
  against the new test file: 18 failed, 5 passed. All 3 genuine observations
  rejected; all 6 development fixtures fail the SDK schema; malformed
  object digests were silently accepted. The 5 passing at base are the
  preserved controls (subject mismatch, missing version, invalid fixture
  stays invalid, provenance bytes, well-formed digest).
- Provenance: pinned schema SHA-256 `219cbd11…6b6a` is byte-identical to
  `l9_ci/schemas/v1/observation.schema.json` at l9-ci-sdk `v2.1.1` (tag
  object `94a9eec6`, commit `0ce94d7d`). `artifact.zip` SHA-256
  `538559dd…0024859` matches its provenance record; its three members match
  the committed observation files.
- Coverage note: pull-request CI runs `tests/contract tests/architecture`
  and `tests/conformance tests/replay tests/adversarial`; it does not run
  `tests/unit`, where the new compatibility test lives.
- NOT RUN: the GitHub-side digest of artifact 16665292979 (Core repository
  not attached for API reads); the pack's 67/67 and 29/29 figures beyond the
  3 genuine and 6 development observations above.

## C2 evidence (Assurance #73)

- The failed CodeQL check (run 49159604351, job 151225127078) analysed head
  `1ed2409ab38033aacdbccb87b511c20626d9f9cc`, an earlier head that added a
  `shadow-nightly` job to `.github/workflows/cross-repo-sdk.yml`
  (`@@ -141,0 +142,80 @@`). The finding,
  `actions/cache-poisoning/poisonable-step`, is annotated at L138, a step
  byte-identical on main.
- Attribution: Core's judge (`l9-ci-core` `org-ci.yml`, `on_change`) counts
  a result as new when its region overlaps a changed span. The only span was
  [142, 221], so the result's region ended on line 142 or later: a
  pre-existing finding was charged to the change. Routed to lane A as a
  finding. NOT RUN: reproducing the SARIF `endLine` with the pinned CodeQL
  bundle.
- At the current head the workflow is not in the diff and CodeQL passes.
- The underlying alert on main stands: on push, schedule and
  workflow_dispatch the job executes l9-ci-sdk at Core's admitted full-SHA
  pin in default-branch context (no cache, read-only token,
  `persist-credentials: false`). Its disposition is a decision packet
  (CICV-C2-ALERT), not a lane-C dismissal.
- #73 content: `docs/producers/l9-ci-sdk.md` matches
  `registry/producers.yaml` (trusted, `>=2.0.0 <3.0.0`, embedded copy
  identical, D-009) and `contracts/generated.py` (`buildDigest`
  `NotRequired`). `scripts/ci.py` 13/13 gates pass at the head (109 passed,
  3 skipped: the cross-repo seam, which runs in CI).

## Acceptance ledger

| work_id | owner | status | exact_input_revision | exact_output_revision_or_artifact_digest | merge_PR_and_checks | evidence_scope | negative_control_results_or_NOT_RUN | hosted_run_attempt_and_subject | measured_outcome | blocker_owner_and_wake_trigger | residual_obligations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | lane C | FIXED_AND_QUALIFIED | l9-harness `c0d16f43` | l9-harness#45 `9300a3b4` | #45, 16/16 green | diagnostic observation validation; dev fixtures vs SDK 2.1.1 schema | pre-fix 18/23 fail as expected; artifact-side digest NOT_RUN | none (MERGED_PENDING_HOSTED after merge) | n/a | CTO merge, then handoff C1→A2 | landed pin to lane A |
| C2-codeql | lane A (judge), Assurance owner (alert) | INVALID_OR_OUT_OF_SCOPE for #73; BLOCKED for the main alert | l9-assurance `1ed2409a`, l9-ci-core `a74d6562` | n/a | #73 green at `21676ebb` | changed-lines attribution of one CodeQL result | SARIF endLine reproduction NOT_RUN | n/a | n/a | lane A fix; CTO answer to CICV-C2-ALERT | attribution fix keeps a start-on-added-line result blocking |
| C2-#73 | lane C | VERIFIED_SATISFIED | l9-assurance `cc475c4a` | l9-assurance#73 `21676ebb` | #73, 19/19 green | producer doc vs registry; report vs tree; repository gates | n/a (docs and metadata only) | n/a | n/a | CTO merge | none |
| C2-seams | lane C with B2/A3 | not started | | | | metadata generator conflict; control applicability | | | | | |
| C-scan (found in lane) | lane C | FIXED_AND_QUALIFIED pending PR checks | l9-harness `c0d16f43` | this PR | this PR | source scanners and validate_repository exclusions | regression test 3/3 fail before the fix, 3/3 pass after | n/a | regenerated inventories equal `git ls-files` minus the declared exclusions | none | none |
| C3 | lane C | BLOCKED | | | | hosted shadow review | | | | waits for A2's landed hosted run | |
