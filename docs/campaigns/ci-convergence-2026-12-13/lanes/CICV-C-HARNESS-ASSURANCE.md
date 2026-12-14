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

Both were merged by the CTO at the heads above (CICV-M2): l9-harness#45 as
`0fc568a559f8b309a29f85d6539287fa192af639` (the C1→A2 pin) and
l9-assurance#73 as `a4b5555199d91ea35f1403cb861ec3bb6759b294`.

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

## C2 seams: what the source owners settle, and what they do not

- **Profiles.** `registry/profiles.yaml` in l9-assurance admits exactly one
  profile, `l9.pull-request` 1.0.0. A nightly subject evaluated under it is
  judged against pull-request controls while the nightly leg judges a
  findings ratchet: the two verdicts are **noncomparable**. Comparison is
  limited to the same obligation (revision consistency, SDK validation,
  mandatory findings). Missing authority: an admitted scheduled/nightly
  profile, or a ruling that nightly subjects are out of comparison scope.
- **Applicability.** Every control in `controls/ci/*.yaml` declares
  `applicability` as `{"subjectKind": "git-revision"}` only. No admitted rule
  makes `L9.CI.TRANSPORT_PACKET` not-applicable to a repository without a
  transport packet, so it remains **indeterminate**, never N/A or pass, and an
  uploaded artifact is not evidence of a packet. Missing authority: an
  admitted applicability predicate and a named transport validator.
- **Metadata format.** Harness `scripts/update_manifest.py` and Assurance's
  generator each own their `MANIFEST.md` ("# Manifest", bound into their
  source identity); the SDK `l9.repository-metadata` projector compares
  against "# Consolidated Manifest". Neither source names one owner of the
  format, so the control's failure on these two repositories is **an
  ownership conflict**, not drift. Missing authority: the named owner of the
  `MANIFEST.md` format.
- **Policy disagreement (WP4).** Core's advisory classification of
  `dangerous-subprocess-use-tainted-env-args` against Assurance's
  `no-matching-findings` for high severity is already with the founder from
  #73. Nothing was suppressed; Assurance keeps reporting `fail`.

## Acceptance ledger

| work_id | owner | status | exact_input_revision | exact_output_revision_or_artifact_digest | merge_PR_and_checks | evidence_scope | negative_control_results_or_NOT_RUN | hosted_run_attempt_and_subject | measured_outcome | blocker_owner_and_wake_trigger | residual_obligations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | lane C | HOSTED_PROVEN (see CICV-C3-HOSTED-REVIEW.md) | l9-harness `c0d16f43` | l9-harness#45 `9300a3b4`, merged `0fc568a5` | #45, 16/16 green | diagnostic observation validation; dev fixtures vs SDK 2.1.1 schema | pre-fix 18/23 fail as expected; artifact-side digest NOT_RUN | run 49248398464 attempt 1, 29 subjects | 0 Harness invalid-evidence | none | none |
| C2-codeql | lane A (judge), Assurance owner (alert) | INVALID_OR_OUT_OF_SCOPE for #73; BLOCKED for the main alert | l9-assurance `1ed2409a`, l9-ci-core `a74d6562` | n/a | #73 green at `21676ebb` | changed-lines attribution of one CodeQL result | SARIF endLine reproduction NOT_RUN | n/a | n/a | lane A fix (judge); main alert stays open per CICV-D8, disposition founder-reserved | attribution fix keeps a start-on-added-line result blocking |
| C2-#73 | lane C | VERIFIED_SATISFIED | l9-assurance `cc475c4a` | l9-assurance#73 `21676ebb`, merged `a4b55551` | #73, 19/19 green | producer doc vs registry; report vs tree; repository gates | n/a (docs and metadata only) | n/a | n/a | none | none |
| C2-profile | founder (profile admission) | BLOCKED | l9-assurance `a4b55551` | n/a | n/a | nightly subjects vs the only admitted profile `l9.pull-request` | n/a | n/a | recorded noncomparable | founder decision on a scheduled profile (packet CICV-C2-PROFILE) | compare only same-obligation controls |
| C2-metadata | founder (format owner) | BLOCKED | l9-harness `0fc568a5`, l9-assurance `a4b55551` | n/a | n/a | `MANIFEST.md` format ownership vs `l9.repository-metadata` | genuine drift must still fail | n/a | REPOSITORY_METADATA fail on Harness and Assurance is an ownership conflict, not drift | founder names the format owner (packet CICV-C2-METADATA) | no regeneration of either side until decided |
| C-scan (found in lane) | lane C | FIXED_AND_QUALIFIED, merged #46 `17ebcb9f` | l9-harness `c0d16f43` | #46 | #46, 16/16 green | source scanners and validate_repository exclusions | regression test 3/3 fail before the fix, 3/3 pass after | n/a | regenerated inventories equal `git ls-files` minus the declared exclusions | none | none |
| C3 | lane C | MEASURED_OUTCOME (see CICV-C3-HOSTED-REVIEW.md) | Core `b47e057d` | artifact `sha256:d8835eee…` | review PR | 11 fails classified | 6/8 manifest renders reproduced | run 49248398464 | 0 evaluator malfunction | R1/R2 lane A; pr-repair drift lane B | CEG rule; topology and deploy |
| C2-portable (CICV-M43) | lane C | VERIFIED_SATISFIED for (a) and (b); FIXED_AND_QUALIFIED pending l9-assurance#74 for (c) | Core `a33d890e`, SDK `7a980c93`, Harness `e818eed6`, Assurance `a4b55551` | l9-assurance#74 | #74 | binding of evidence to the execution subject; refusal of a different subject, incomplete evidence and a changed obligation | (c) 4/4 refusal tests fail with the refusals disabled | n/a | no field is keyed to a session or account | none | machinery identity bound at version level only; obligation digest omits control content |

## Portable evidence (CICV-M43)

Directive CICV-M43 (master MC-M08, approved MC-A24): evidence binds to the
execution subject, never to the requesting session or account. Read-only
map at Core `a33d890e`, SDK `7a980c938f7a` (l9-ci 2.2.0), Harness
`e818eed6`, Assurance `a4b55551`. Paths: Core receipt schema
`.l9/core-analyze-receipt.schema.json`; SDK observation schema
`l9_ci/schemas/v1/observation.schema.json`; Assurance decision schema
`schemas/v1/decision.schema.json` and admission
`src/l9_assurance/evidence/admission.py`; Harness
`src/l9_harness/observations/validate.py`.

### Coordinate map

| Coordinate | Core receipt v4 | SDK observation | Assurance (admission and decision) | Harness |
|---|---|---|---|---|
| Repository | `repository` L37 | `subject.repository` L86-95 | `EVIDENCE_SUBJECT_MISMATCH` admission L202-205; decision `subject` L21 | whole `subject` compared, `validate.py` L109-110 |
| Exact revision | `tested_revision` L58, `requested_revision` L61 | `subject.revision.commit` L96-102 (40 or 64 hex) | `EVIDENCE_REVISION_MISMATCH` L211-214 | same comparison, L109-110 |
| Scope | `selected_suite` L114, `completeness` L223 (`scope`) | `check.id` L110-127 | control `evidenceRequirements` (`controls/evaluate.py` `_matches_requirement` L237-245) | `check` fields required, L93-99 |
| Configuration and dependency coordinates | `workflow_path` L93, `workflow_blob` L99, `base` L64 | `check.configurationDigest` L124, required L127 | `configuration_digest_required` enforced, admission L319-320 | not checked (diagnostic only) |
| Machinery identity | `core_sha` L90 | `producer.id`/`version` L70-79, optional `buildDigest` L75 | decision `evaluator` `{id, repository, version}` L203-229; producer range and revocation, admission L233-274 | producer id and version required, `validate.py` L76-92 |
| Execution identity | `run_id` L41, `run_attempt` L45, `job` L49, `matrix_id` L52 | `execution.runId`/`attempt` L133-134 | carried in the admitted envelope; replay detection L398-448 | `execution` fields required, L100-108 |
| Results and completeness | `verdict` L274, `obligations` L226, `completeness` L223, `phases` counts | `execution.status` L135 (`passed`, `failed`, `error`, `skipped`), `summary` L144 | status authorization L311-317; control reduction (`controls/evaluate.py` L46-101) | status vocabulary, L104-105 |
| Artifact integrity | `raw_report` L336 with `sha256` L390 | `artifacts[].digest` L7-26, L156 | `EVIDENCE_PAYLOAD_DIGEST_MISMATCH` L383-387; decision `evidenceManifest[].digest` L121-140 | `artifact.zip` and observation digests in fixture provenance |
| Currentness | none in the receipt (no timestamps) | `execution.startedAt`/`completedAt` L136-137 | freshness window, `EVIDENCE_STALE` admission L331-357; decision `issuedAt` L199 | not checked |

**Session or account binding: none found.** A search of the four contracts
for `session`, `account`, `actor`, `user`, `login`, `email`, `token`,
`sender` and `triggering_actor` finds only the receipt's `counts.sessions`
(L428-431), an integer count of pytest sessions. `owner` in the Assurance
subject and waiver schemas is the repository owner, part of the repository
coordinate. The decision's optional `evaluator.executionIdentity` (decision
schema L217) is unconstrained, but no code at `a4b55551` sets it.

**Gaps (not session binding, reported to the CTO):**

- Machinery identity is bound at version level only. A decision records the
  evaluator as `{id: l9-assurance, repository, version: 2.1.1}`, without a
  commit or build digest; the genuine SDK observations carry no
  `buildDigest`. The pins live in Core's workflow (`nightly-sink.yml`
  L2598-2599), not in the evidence.
- The decision binds its obligation by `profile.digest = sha256(profile)`
  (`evaluator/evaluate.py` L146-150). The profile names controls by
  `{id, version}` only, so a control definition whose content changes
  without a version bump leaves that digest unchanged. The protocol bundle
  digest is in the engine configuration but not in the decision.
- Core's receipt carries no timestamp, so currentness is supplied by the
  projector's caller (SDK `tests_observation.py` module docstring).

### Refusal proofs

| Case | Proof | Result |
|---|---|---|
| (a) different subject | Existing tests: Assurance `tests/unit/test_validation_admission.py`, `tests/cross_repo/test_sdk_validation_control.py`, `tests/cross_repo/test_repository_metadata_control.py`; Harness `tests/unit/test_sdk_observation_compatibility.py::test_genuine_observation_wrong_subject_is_rejected`. Executed by lane C on the genuine nightly bundle (C2) | wrong revision 3/3 rejected `EVIDENCE_REVISION_MISMATCH`; wrong repository 3/3 rejected `EVIDENCE_SUBJECT_MISMATCH` |
| (b) incomplete evidence | Existing tests: Assurance `tests/unit/test_control_requirement_reduction.py`, `tests/unit/test_dependency_unknown_handling.py`. Executed by lane C on the genuine bundle (C2). Upstream, SDK `receipt_tests_status` (`tests_observation.py` L94-127) maps an `incomplete` or `unknown` verdict and incomplete collection to `error`, never `passed` (L111, L120) | mandatory-findings evidence removed: control `indeterminate`, `CONTROL_EVIDENCE_MISSING`; lint, tests and transport packet without evidence: `indeterminate`, `CONTROL_CARDINALITY_VIOLATION`, never `pass` |
| (c) changed obligation | No test existed (only an unknown check id). Added in l9-assurance#74, tests only: revoked check version, raised `minimumCheckVersion`, profile and policy selection at another version, with a baseline | revoked version rejected `EVIDENCE_CHECK_UNAUTHORIZED`; raised minimum: control `indeterminate`, verdict not `pass`; other profile or policy version refused, exit 41. Negative control: with each refusal disabled in a scratch copy, 4/4 refusal tests fail |
