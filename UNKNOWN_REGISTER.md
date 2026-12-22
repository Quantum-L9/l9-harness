# Unknown Register

| ID | Unknown | Impact | Resolution evidence required |
|---|---|---|---|
| UNKNOWN-001 | Reconciliation of this source graph against the live `Quantum-L9/l9-harness` repository | Merge and migration reconciliation. The live commit is no longer unknown: release `v2.0.4` is commit `2849072d14ab772d9cdf7f02a2360d537994f6ed`. No Phase 0 inventory is recorded | Phase 0 inventory against that commit |
| UNKNOWN-002 | Repository license and distribution authorization | Publication and external redistribution | Owner-approved license file |
| UNKNOWN-003 | Immutable Assurance production release tuple | Production Assurance adapter | Release artifact, commit, executable digest, registries, fixtures, SBOM, provenance, and promotion ADR |
| UNKNOWN-004 | Registered production `l9.assurance-plan` schema and digest | Semantic production plan parsing | Assurance schema-registry publication and conformance fixtures |
| UNKNOWN-005 | Approved SDK version, build digests, check versions, and revocation policy | Authoritative observation production | Joint Assurance/SDK producer authorization record |
| UNKNOWN-006 | Authority-published canonicalization vectors | Cross-language and authority canonical-digest claims | Immutable vector bundle and digest |
| UNKNOWN-007 | CI Core shadow-parity completeness and promotion threshold | Production integration decision. `l9-ci-core` runs Harness (`collect`, `replay`, `package`) every night in shadow only (`nightly-sink.yml`, `nightly-full-suite.yml`); nothing reads the result as a gate. No promotion threshold is defined | Hosted end-to-end comparison report with no unresolved disagreement, and a recorded promotion threshold |
| ~~UNKNOWN-008~~ RESOLVED | Ruff result for this exact source tree | Style and lint gate. Resolved: hosted CI runs the pinned Ruff 0.16.6 (`ruff check`, `ruff format --check`) on every push and passes | Hosted `ci` run 50831230012 on `e37ed72` |
| ~~UNKNOWN-009~~ RESOLVED | mypy strict result for this exact source tree | Static type gate. Resolved: hosted CI runs the pinned mypy 1.17.1 in strict mode on `src/l9_harness` on every push and passes | Hosted `ci` run 50831230012 on `e37ed72` |

Unknowns are not converted into passing claims. Harness-owned runtime approval does not authorize production cross-repository integration.

## Distribution note

The 2.0.4 source identity proves internal source-to-wheel-to-sdist lineage. It does not resolve `UNKNOWN-001`: `distribution/source-identity.json` still records `sourceCommit` as `UNKNOWN_REPOSITORY_UNAVAILABLE` (the value `scripts/generate_source_identity.py` writes), so it does not assert the release commit as its upstream source commit.
