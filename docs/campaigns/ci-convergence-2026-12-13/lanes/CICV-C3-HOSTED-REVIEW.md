# CICV-C3: review of the first hosted shadow run (CI-CONVERGENCE-2026-12-13)

Lane C's independent review of lane A2's first natural hosted shadow run,
and the C2 independent verification it builds on. Evidence only: it admits,
promotes, waives and decides nothing (L9-EVIDENCE-001, L9-PROMOTION-001). No
consumer test, scanner or nightly was re-run to make a control green.

## Subject of the review

| Item | Value |
|---|---|
| Run | l9-ci-core 49248398464, event `schedule`, 2026-12-14T08:52:51Z |
| Core head | `b47e057d0dca321792eadc397729e09854246f16` |
| Job | "Shadow evaluation (advisory)", conclusion success |
| Artifact | `l9-nightly-shadow-49248398464-1`, id 16733057819, zip `sha256:d8835eee281eca93d1ed0c840a7debf5833c8b02b366a040966b87f93cb900cb` |
| Evaluator pin | l9-assurance `3ed260355a13c8bd40886fc833bf2bb1fef8cc4d` (`nightly-sink.yml` L2598) |
| Harness pin | l9-harness `0fc568a559f8b309a29f85d6539287fa192af639` (`nightly-sink.yml` L2599) |
| Reporter | Core `tools/nightly_shadow.py` at the head above |

Source of the per-subject decisions: the CTO downloaded and verified the
artifact and extracted the determinate fails (CTO ANSWER CICV-M23); lane C
has no REST access to l9-ci-core artifacts. Every other statement below was
checked by lane C against the repositories at the stated revisions.

The evaluator pin and the l9-assurance tree verified in C2 (`a4b55551`, tree
`386cb8dc`) have no difference in `src`, `registry`, `controls` or
`profiles`, so the C2 verification exercised the same evaluator code.

## Shadow execution is not control success

The job is green whenever no subject is a malfunction and every input is
readable (`nightly_shadow.py` module docstring). Its success therefore
proves that every tool behaved within its contract for 29 subjects: Harness
collect, replay and package byte-identical; 67 observations admitted, none
rejected; two evaluations byte-identical 29/29; every decision verified.

It proves nothing about the controls. Of the 29 decisions, 11 are
determinate `fail` and 18 are `indeterminate`; none is `pass`. No decision
is signed (`signatureStatus: not-present`), and none is compared with an
authoritative verdict, because the sink's legs publish none.

## Reporter findings (Core, routed to lane A)

| # | Location | Finding | Class | Negative control to keep |
|---|---|---|---|---|
| R1 | `nightly_shadow.py` `evaluate_subject`, the final `Outcome` | A determinate verdict with no comparator is filed under category `missing-evidence` ("Assurance fail; no authoritative leg verdict"). Nothing is missing from the evidence; the comparator is absent, which the record's own `comparison.status: not_comparable` already says. The headline "29 missing-evidence" hides 11 determinate fails. | reporter defect | a subject with no artifact stays `missing-evidence` |
| R2 | `nightly_shadow.py` `evaluate_subject`, the `indeterminate` branch | Every `indeterminate` decision is given the detail "a mandatory control has no admissible evidence", from the verdict alone. Assurance also yields `indeterminate` for an execution error or a skipped check (`unknownCategory: environment-uncertainty`, l9-assurance `controls/evaluate.py`). The cause is asserted, not derived (L9-UNKNOWN-001). | reporter defect | an observation with `execution.status: error` must not be reported as missing evidence |

Both were accepted by the CTO (CICV-M23) and routed to lane A.

## The 11 determinate fails

### `L9.CI.MANDATORY_FINDINGS_ABSENT` (3 subjects, `CONTROL_MANDATORY_FINDING_PRESENT`)

| Subject | Open mandatory findings | Classification | Confirmed by lane C | Not confirmed |
|---|---|---|---|---|
| l9-ci-core | 2, rule `python.lang.security.audit.dangerous-subprocess-use-tainted-env-args` (high), paths include `tools/l9_bindings/readiness.py`, `tools/pr_class.py` | **differing obligation** (WP4): Core's `semgrep-policy.yaml` v4 classifies the rule advisory; Assurance's control fails any open high finding | `tools/pr_class.py` L482 and L517 at `b47e057d` run a fixed `git` argv without a shell, and every revision is checked as a full commit id first: no injectable flow | the flagged line in `tools/l9_bindings/readiness.py`, which has no direct subprocess call at `b47e057d` |
| Cognitive.Engine.Graphs | 1; the observation carries `dangerous-subprocess-use-tainted-env-args` and `python-logger-credential-disclosure` | **differing obligation** if the mandatory finding is the subprocess rule (as on 2026-12-13, `tools/scanner_outcomes.py:296`); **true-defect candidate** if it is the credential-disclosure rule at high severity | none (repository not read) | which rule is the mandatory one, and its severity |
| l9-graphiti-memory | 1; the observation also carries `L9-PYTHON-SQL-STRING-FORMAT` (informational, so not the mandatory one) | **differing obligation** (WP4), consistent with 2026-12-13 (`tools/phase6/scripts/collect_host_evidence.py:90`) | the informational rule cannot be the mandatory finding | the mandatory finding's rule and path tonight |

The WP4 conflict is with the founder (#73 report). Nothing was suppressed
and the severity is unchanged; Assurance keeps reporting `fail`.

### `L9.CI.REPOSITORY_METADATA` (8 subjects, `CONTROL_POSITIVE_FAILURE`)

Lane C rendered the manifest with l9-ci-sdk v2.1.1
(`build_repository_manifest`, tracked files only, as Core invokes the
projector with `--tracked-only`, `nightly-sink.yml` L790) at each readable
revision and compared it byte for byte with the committed `MANIFEST.md`.
Every readable subject reproduces the failure.

| Subject | Revision | Committed format | Committed / rendered SHA-256 (prefix) | Classification |
|---|---|---|---|---|
| l9-harness | `17ebcb9f` | "# Manifest", own generator (`scripts/update_manifest.py`, bound into `distribution/source-identity.json`; its own check passes) | `abdba364` / `7915a6ae` | **differing obligation**: format ownership conflict (CICV-C2-METADATA) |
| l9-assurance | `a4b55551` | "# Manifest", own generator (`scripts/generate_inventory.py`; its own check passes) | `12da2f88` / `0acb7514` | **differing obligation**: format ownership conflict |
| l9-pr-repair | `77166596` | "# Consolidated Manifest", the SDK's own format | `ad54fc5b` / `e44fb81a` | **true drift**: the committed manifest declares 226 files against 238 tracked, still lists three removed files (`.github/workflows/l9-nightly.yml`, `.pre-commit-config.yaml`, `requirements-ci.txt`) and omits 14 tracked ones |
| SEO-Bot | `bce953fb` | "# L9 SEO Bot Repository Manifest", hand-authored, no generator in the repository | `da7a431e` / `0fa78313` | **differing obligation**: the repository's manifest is not in the SDK format and no format owner is named |
| Website-Bot | `6bfb141b` | L9_META documentation header, no generator in the repository | `c29a9b12` / `c5a72e23` | **differing obligation**, as SEO-Bot |
| l9-node-template | `3a03fb13` (current head; the evaluated revision was not in the extract) | L9_META pack-manifest header, no generator in the repository | `85bcc5c6` / `76cc0000` | **differing obligation**, as SEO-Bot, at the head read |
| l9-constellation-topology | not read | not read | not read | **not confirmed**: private repository, not readable from lane C |
| l9-deploy | not read | not read | not read | **not confirmed**: private repository, not readable from lane C |

The l9-pr-repair drift belongs to that repository's owner (lane B); lane C
does not touch it, and l9-pr-repair#115's branch stays untouched.

## No evaluator malfunction observed

Nothing in the reviewed data points to the evaluator: the 11 fails are
explained by the evidence (a reported finding or a reported manifest
difference), the 18 indeterminate decisions by controls whose evidence no
producer supplies (lint, tests, transport packet: #73 report B1, B2), and the
replays are byte-identical. The comparison with Core verdicts stays
noncomparable beyond the same-obligation controls (CICV-C2-PROFILE).

## C2 independent verification (genuine artifacts)

Run by lane C with the l9-assurance CLI at tree `386cb8dc` (identical to the
evaluator pin's code) on the genuine nightly bundle preserved in this
repository (`tests/fixtures/sdk-observation-bundle/nightly-49089340838-l9-harness`,
subject `Quantum-L9/l9-harness@c0d16f43`), received-at and evaluation time
2026-12-13T08:52:26Z.

| Case | Result |
|---|---|
| Genuine admission | 3 accepted, 0 rejected, 0 quarantined, 0 duplicate; all eight validations pass |
| Decision | `dec_24435feea95a33e04b1894b13a8231eafc77713d`, verdict `fail`, `decision.json` SHA-256 `bfc86f2d…a5773a` |
| Deterministic replay | second evaluation byte-identical |
| Verify | valid, `signatureStatus: not-present`, digest `8a06b662d8b6…` (matches the l9-harness row of the #73 report) |
| Controls | revision consistency, SDK validation, mandatory findings `pass`; repository metadata `fail`; lint, tests, transport packet `indeterminate` (`CONTROL_CARDINALITY_VIOLATION`, `unknownCategory: missing-evidence`) |
| Mandatory-findings evidence removed | that control `indeterminate` (`CONTROL_EVIDENCE_MISSING`); decision SHA-256 `88d13c8c…7033b7` |
| Tampered artifact digest | rejected, `EVIDENCE_PAYLOAD_DIGEST_MISMATCH` |
| Wrong revision | 3/3 rejected, `EVIDENCE_REVISION_MISMATCH` |
| Wrong repository | 3/3 rejected, `EVIDENCE_SUBJECT_MISMATCH` |
| Producer without a version | rejected, `EVIDENCE_SCHEMA_INVALID` |
| Malformed present `buildDigest` | rejected, `EVIDENCE_SCHEMA_INVALID` |
| Verdict flipped in a decision | `verify` invalid: "verdict pass does not match control reduction fail" |

Scope: one subject, not 29.

## Ledger rows

| work_id | owner | status | exact_input_revision | exact_output_revision_or_artifact_digest | merge_PR_and_checks | evidence_scope | negative_control_results_or_NOT_RUN | hosted_run_attempt_and_subject | measured_outcome | blocker_owner_and_wake_trigger | residual_obligations |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | lane C | HOSTED_PROVEN | l9-harness `0fc568a5` | n/a | #45 | 67 genuine observations admitted, Harness collect/replay/package byte-identical in the hosted run | C1 pre-fix control 18/23 fail | run 49248398464 attempt 1, 29 subjects | 0 Harness invalid-evidence, 0 malfunction | none | none |
| C2-verify | lane C | VERIFIED_SATISFIED | l9-assurance tree `386cb8dc` | decision `bfc86f2d…` | n/a | one genuine subject | all seven executed, listed above | n/a | replay byte-identical | none | 29-subject independent replay NOT_RUN |
| C3 | lane C | MEASURED_OUTCOME | Core `b47e057d`, evaluator `3ed26035`, Harness `0fc568a5` | artifact `sha256:d8835eee…` | this PR | 11 determinate fails classified; 18 indeterminate explained | manifest render reproduced on 6/8; 2 private NOT_RUN | run 49248398464 attempt 1 | 0 evaluator malfunction; 2 reporter defects; 1 true drift; 1 true-defect candidate | R1/R2 lane A; pr-repair drift lane B; CEG finding owner | confirm CEG mandatory rule; read topology and deploy |
