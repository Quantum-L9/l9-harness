# B-HARNESS — genuine SDK observations through the harness and Assurance

Campaign: `ci-activation-12-12`, lane B (P0) HARNESS, assignment `M-ASN-CI-222`. Lane repository:
`Quantum-L9/l9-harness` at the immutable commit `38f24abb0c910d19c5b0cd055b63b8e82662d1ae` (no
release). Operator law: connect, activate, integrate only; nothing new. Write paths: `tests/fixtures/**`
and this report.

Evidence: [`tests/fixtures/sdk-observation-bundle/core-canary-48916481816/`](../../../tests/fixtures/sdk-observation-bundle/core-canary-48916481816/).

## Results

| Step | Verdict | Evidence |
|---|---|---|
| 1. Collect and preserve | PASS | run `48916481816` (l9-ci-core, Promotion canary, `success`, head `c9d3462d`), artifact `16589739858`; downloaded zip sha256 `969b3f73…cdfba` equals the digest GitHub reports; members preserved byte for byte (`provenance.json`) |
| 2. Deterministic replay ×2 | PASS | `l9-harness collect` twice: index sha256 `974d8777ad092a9149b326182d85de22a7023c35a5f4300acbe53eb95c0ce0b3` both times; `l9-harness package` twice: zip sha256 `9baa302d10e90d909354127c9e97eb22f8196c36ffd562e836cd83b710e2b83c` both times; `l9-harness replay` of the two indexes: `pass`, 0 semantic and 0 operational mismatches |
| 3. Real Assurance CLI | PASS (integrity, binding); verdict ADVISORY | `l9-assurance` v2.1.1 (tag object `59578ab8`, commit `3ed26035`): `evidence admit` 2 accepted, 0 rejected (integrity, subject, producer, authorization validations pass; trusted producer registry as lane A, l9-assurance#70); `evaluate --profile l9.pull-request --policy l9.organization-default` verdict `fail` (exit 20), decision `dec_c92f785959300db97d235a355fdb56d3b34146fd`; `verify` `valid: true`. Admission report `c10fbeb8…76cc`, decision `2a002fe8…6824`, evidence manifest `e49de45c…10ced8`, decision digest `f4b3d060…9ebdc`: byte-identical to lane A's independent run. The `fail` is Assurance's own judgement (`L9.CI.MANDATORY_FINDINGS_ABSENT`: two open `high` Semgrep findings Core classifies advisory; four controls indeterminate for missing evidence), recorded by lane A as Mismatch A |
| 4. Negative conformance | PASS | 4 mutated cases, each rejected by `l9-assurance evidence admit` as designed (`negative/*/expected.json`): `tampered-payload` `EVIDENCE_SCHEMA_INVALID`; `subject-mismatch` `EVIDENCE_REVISION_MISMATCH`; `unsupported-schema-version` `EVIDENCE_SCHEMA_UNSUPPORTED`; `missing-producer` `EVIDENCE_SCHEMA_INVALID`. `l9-harness collect` also flags each (e.g. `EVIDENCE_SUBJECT_MISMATCH`, `summary:finding-count-mismatch`, `missing:producer`) |
| 5. Drift report | ADVISORY | see below |

## Drift: SDK 2.1.1 observation schema versus the fixtures

Schema: l9-ci-sdk `v2.1.1` (`0ce94d7d`) `l9_ci/schemas/v1/observation.schema.json`, sha256
`219cbd11edb958e09578d0450469acdd85c357d18ca1de9356cd270290c56b6a`, validated with JSON Schema 2020-12.

| # | Drift | Evidence |
|---|---|---|
| D1 | Every harness development fixture in `fixtures/sdk/valid/` (6 files) fails the SDK 2.1.1 schema | extension namespace `quantum-l9.fixture` does not match `^[a-z0-9]+(?:\.[a-z0-9-]+)+$`; `subject.revision.treeDigest` is `null`, the schema requires an object |
| D2 | The harness rejects genuine SDK observations | both genuine observations validate against the SDK schema, but `l9-harness collect` and `conformance producer` report `producer:missing-buildDigest`: the SDK sets `producer.buildDigest` only when a build digest is supplied (`l9_ci/integration/observation.py:223`), the harness requires it (`src/l9_harness/observations/validate.py`) |
| D3 | No genuine SDK 2.1.1 observations from a green run exist | the preserved bundle is SDK 2.1.0; Core's default SDK pin is still the 2.1.0 candidate; the only 2.1.1 observations so far come from run `48921825258`, conclusion `failure` (l9-assurance qualification F1) |
| D4 | `fixtures/sdk/invalid/missing-fields.json` is invalid against the SDK schema too | expected: it is a negative fixture |

D1 and D2 are recorded, not repaired: this lane writes only fixtures and this report.

## Known blocker: production adapter

The production adapter needs an SDK capability manifest that the SDK does not emit. Per
[`docs/runbooks/authority-unavailable.md`](../../runbooks/authority-unavailable.md), verbatim:
"Allow opaque development capture only. Production adapter activation remains blocked."
`docs/boundaries-v0.1.md` records that `contracts/sdk.py::validate_sdk_authority` requires a manifest
`l9-ci-sdk` does not publish (UNKNOWN-005); l9-ci-sdk 2.1.1 contains none of `acceptedBuildDigests`,
`producerAuthorization`, `publicContractDigest` or `authorizedChecks`. Only the diagnostic and replay
surfaces (`collect`, `package`, `replay`, `conformance`) ran; `plan` and `run` were not. No manifest was
built and no development fixture was treated as authority.

## Non-goals kept

No nightly or manual redispatch, no new format, registry or secret, no CI workflow or schedule edit.
