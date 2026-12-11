# R-HOBS-F4 — boolean summary counts passed observation preflight and producer conformance

Campaign: `rem-ci-meta-topo`. Lane: `R-HOBS` (builder).

Brief-SHA256: 334130539956686e8e67433d6b723e1bbcda6b8e266c2c7ecc3e761843cba6c4

## Defect evidence

`src/l9_harness/observations/validate.py` `validate_observation` checks each
`summary` count (`findingCount`, `warningCount`, `errorCount`,
`informationalCount`) with `isinstance(value, int) and value >= 0`. In Python,
`bool` is a subclass of `int`, so JSON `true` and `false` passed. The
finding-count cross-check `summary.findingCount != len(findings)` did not catch
them either, because `False == 0` and `True == 1`. An observation whose summary
counts were booleans was therefore reported structurally valid. That verdict
feeds the observation index (`observations/index.py`) and producer conformance
(`conformance/producer.py:22`), so a non-conformant producer passed.

Reproduced at base `32dc315` (the head of #41, which this PR stacks on; the
validator is unchanged from `main` `6f80b84`) by
`tests/unit/test_observation_validation.py::test_boolean_summary_count_is_rejected`.
All eight cases (four fields × `true`/`false`) fail because the observation is
reported valid.

## Root cause and fix

The owner is the count check in `validate_observation`, which now also rejects
`bool`. Every other outcome of the validator is unchanged.

Paths changed:

- `src/l9_harness/observations/validate.py`
- `tests/unit/test_observation_validation.py` (regression test appended;
  nothing removed)
- `docs/campaigns/rem-ci-meta-topo/lanes/R-HOBS-F4.md` (this spec)
- the generated self-description (`FILETREE.md`, `MANIFEST.md`, the
  tracked-file index, `distribution/source-identity.json` and
  `docs/validation/repository-validation.json`), regenerated with the README
  acceptance ladder

## Stacking

Stacked on l9-harness#41 (R-HOBS-F3), which also regenerates the
self-description files. Merge #41 first.

## Acceptance criteria

- [x] All eight cases fail at the PR base.
- [x] All eight pass at the PR head, and the existing validation tests (valid
  fixture, count mismatch, invalid JSON) are unchanged and pass.
- [x] No existing test, assertion or coverage is removed, skipped or weakened.
- [x] The fix sits in the defect's owner and touches only the paths listed above.
- [ ] Every required and non-required check on the PR head is green (see the PR).
- [x] Downstream consumers: the validator's return shape and reason codes are
  unchanged. `summary:invalid-<field>` is the existing code, now also returned
  for a boolean. Every fixture in `fixtures/` uses integer counts, and the full
  suite passes.
