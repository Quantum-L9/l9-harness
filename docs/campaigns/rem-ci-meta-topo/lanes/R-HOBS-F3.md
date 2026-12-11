# R-HOBS-F3 — observation collection followed symlinked directories out of the workspace

Campaign: `rem-ci-meta-topo`. Lane: `R-HOBS` (builder).

Brief-SHA256: 334130539956686e8e67433d6b723e1bbcda6b8e266c2c7ecc3e761843cba6c4

## Defect evidence

`src/l9_harness/execution/engine.py` `execute_step` collects a step's
observations by expanding each `observationGlobs` pattern under the execution
workspace and copying every match into the run's evidence. It skipped a match
only if the final path component was a symlink (`source.is_symlink()`).

`IsolatedWorkspace` (`execution/workspace.py`) clones the subject commit, so a
symlinked directory committed in the subject survives into the workspace. With
`reports -> /some/host/path` and the pattern `reports/*.json`, `Path.glob`
traverses the symlinked directory, every match is a regular file whose last
component is not a symlink, and the collector copies host files from outside
the workspace into the observations. Observation collection runs on the host
even under the container adapter, so this reaches files the containerised step
could never read, and it needs no code execution: a committed symlink is
enough. The repository already prohibits parent-directory symlinks for archive
extraction (`security/archives.py:56`, "Extraction parent symlink is
prohibited"); observation collection was the path that did not.

Reproduced at base `6f80b84` by
`tests/adversarial/test_observation_collection_confinement.py`. Three tests fail
because the secret file outside the workspace is copied, or the symlink alias
is collected:
`test_symlinked_directory_is_not_followed_out_of_the_workspace`,
`test_nested_symlinked_directory_is_not_followed` and
`test_symlinked_directory_inside_the_workspace_is_not_followed`.
`test_regular_nested_observations_are_still_collected` passes at base and pins
unchanged behaviour.

## Root cause and fix

The owner is observation collection in `execute_step`. The leaf-only check is
replaced by `_confined_regular_file`, which accepts a match only if it is
lexically under the workspace with no `..` component, every path component
below the workspace root is not a symlink, and it is a regular file. Rejected
matches are skipped, exactly as a leaf symlink was before, so the record shape
and the treatment of legitimate observations are unchanged.

Paths changed:

- `src/l9_harness/execution/engine.py`
- `tests/adversarial/test_observation_collection_confinement.py` (new
  regression test)
- `docs/campaigns/rem-ci-meta-topo/lanes/R-HOBS-F3.md` (this spec)
- the repository's generated self-description (`FILETREE.md`, `MANIFEST.md`,
  the tracked-file index, `distribution/source-identity.json` and
  `docs/validation/repository-validation.json`), regenerated with the README
  acceptance ladder, never edited by hand

## Acceptance criteria

- [x] The three named tests fail at the PR base.
- [x] All four tests pass at the PR head.
- [x] No existing test, assertion or coverage is removed, skipped or weakened.
- [x] The fix sits in the defect's owner and touches only the paths listed above.
- [ ] Every required and non-required check on the PR head is green (see the PR).
- [x] Downstream consumers: the execution-record schema and fields are
  unchanged. Only matches reached through a symlinked or `..` path component,
  which are outside the documented evidence contract, stop being collected.
