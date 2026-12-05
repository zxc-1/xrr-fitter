# R23 release acceptance

## Published release 0.2.5 — 2026-10-23

This section records the published 0.2.5 release and supersedes the
2026-10-22 preparation record below. It is not publication approval for any
later version. GitHub state was rechecked on 2026-12-05.

| Scope | Evidence and boundary |
|---|---|
| Release | [`v0.2.5`](https://github.com/zxc-1/xrr-fitter/releases/tag/v0.2.5), published 2026-10-23 and marked latest. Annotated tag object `d858cb760b1ea5ccfa545fb2869052517691eb50` binds commit `377cf3b68ad0a172891ffb68f430fd4f9f6401bf`. Six assets: wheel, sdist, Windows executable and its identity JSON, `artifact-manifest.json` and `release-identity.json` |
| Release identity | `release-identity.json` reports `PASS` for `377cf3b`. Its test manifest was collected at `2430c5ad3285b5fe102d712ecda45b6d4dd52e53` with collection SHA-256 `08686568ec933ac8b6431c3f180c32d98bc529039f15884dc1e4ca30c4d0b24e`; `approved_data` remains `NOT_RUN: owner post-delivery acceptance` |
| Statistical producer | [run 39810747651](https://github.com/zxc-1/xrr-fitter/actions/runs/39810747651), attempt 1, computed the corpus at `1bd9508196455e47737c4f777945918823a1df92` (tree `9e24ee2d159b28b05cbf697ca71c6b18037d4b33`). Preflight, all eight shards, aggregate and release jobs succeeded; the aggregate `tools/verify.py statistical` gate passed for the 220-case corpus |
| Main revalidation | [run 39878640270](https://github.com/zxc-1/xrr-fitter/actions/runs/39878640270) revalidated producer 39810747651 with `compute: false` at merge `4686809cc7ef2683368d97432c91b0652d3f86f6`, whose tree equals the producer tree. Aggregate and release identity passed without new fits |
| Tag workflow | [run 39920873450](https://github.com/zxc-1/xrr-fitter/actions/runs/39920873450), attempt 2 at `377cf3b`: quality, tools, unit, gui, integration, spawn, regression, candidate readiness, distribution, identity, release, Windows build, draft release and checkpoint succeeded. The statistical aggregate reused producer 39810747651 with `compute: false`, so the shard job was skipped by design. `377cf3b` differs from `4686809` only in `verification/r23/tests.json`, which binds the collection to hosted Python 3.12.10 |
| Historical 0.2.4 | [`v0.2.4`](https://github.com/zxc-1/xrr-fitter/releases/tag/v0.2.4) was published later the same day as a historical release. It keeps its original six assets bound to `7c93d06119d38ab169a2e698c8b7612aea5810fb`; no scientific fits were rerun for that publication |
| Evidence retention | Statistical uploads use 14-day retention and `verify.yml` uploads use 1 day. On 2026-12-05 the Actions API listed no artifacts for runs 39810747651 and 39920873450, so their raw shard outcomes can no longer be downloaded. Job logs were still readable on that date and are subject to the repository's log retention |
| Post-release advisory | The `advisories` job of [audit run 47377750135](https://github.com/zxc-1/xrr-fitter/actions/runs/47377750135), attempt 2 on `main` at `12dd010`, reported [GHSA-xmj3-9gf7-h52w](https://github.com/advisories/GHSA-xmj3-9gf7-h52w) against `setuptools==83.0.0`, fixed in 84.1.0. That version is the build backend pinned at `377cf3b`; the 0.2.5 wheel and sdist were built with it. The advisory concerns setuptools' legacy wheel-to-egg installation on Windows, and this project builds through `setuptools.build_meta` without `setup_requires`. [#42](https://github.com/zxc-1/xrr-fitter/pull/42) pins `setuptools==84.2.1` from merge `030d86896d27562c250482da2be328a5d1fd1d05`; its `advisories` check ([audit run 47397056769](https://github.com/zxc-1/xrr-fitter/actions/runs/47397056769)) found no known vulnerabilities in either locked closure. The published 0.2.5 assets were not rebuilt |
| Remaining boundaries | Real-data acceptance is `NOT_RUN`. Windows physical input and native frozen-GUI interaction are unverified. On macOS, accepted structure drop/reorder is UNVERIFIED and Dock quit, OS logout and trackpad inertia are NOT_RUN ([desktop record](macos-desktop-2026-10-21.md)). Advisory coverage of the ensurepip seed, OS and full runtime-loader closure remains incomplete |

## Release preparation — 2026-10-22 (historical)

The published 0.2.5 release above supersedes this preparation snapshot. Its
wording, including "current", "next package" and unmet release acceptance,
describes 2026-10-22.

This section supersedes the undated interpretation of the historical verdict
below. The source now prepares **0.2.5**; this document is not publication approval.

| Scope | Evidence and boundary |
|---|---|
| Integrated source baseline | `07b2bdb9d8ef5342c079c1f33e8f0de403e37744`; PRs #32, #34, #35 and #36 merged |
| Baseline branch verification | [verify 39610101995](https://github.com/zxc-1/xrr-fitter/actions/runs/39610101995) and [audit 39610101749](https://github.com/zxc-1/xrr-fitter/actions/runs/39610101749) completed successfully |
| Published release | `v0.2.3`, published 2026-08-22 |
| Existing draft | `v0.2.4`, tagged 2026-09-16 at `7c93d06119d38ab169a2e698c8b7612aea5810fb`; draft identity and assets retain that commit |
| Next package | `0.2.5` preparation; no new tag or public release is claimed |
| Real-data acceptance | `NOT_RUN`; owner-approved data is unavailable. Synthetic fixtures do not replace it |
| macOS desktop input | Command-Q, application-menu quit/cancel, save/discard exit and unfocused-editor scrolling verified; see the [desktop record](macos-desktop-2026-10-21.md) |
| Windows | At the integrated baseline, [run 39663019105](https://github.com/zxc-1/xrr-fitter/actions/runs/39663019105) passed 117 headless tests, native-platform QtTest rendering/events/save-reopen and CLI EXE checks; [run 39663031877](https://github.com/zxc-1/xrr-fitter/actions/runs/39663031877) built the frozen GUI and passed its offscreen startup smoke. Physical desktop input and native frozen-GUI interaction remain unverified |
| Scientific identity | Project schema `5`, algorithm `xrr-fit-v2-poisson-5`, objective `2`; approved cases and limits are in [V2 acceptance](fitting-algorithm-v2.md) |
| Native dependency coverage | Ordinary locked-pin advisory audit passed on the baseline; reviewed pip 26.2.2 fixes the subsequently identified CVE-2026-13346. Exact-pin advisories, verified build inputs and installed bytes cover different scopes; the ensurepip seed, OS and full runtime-loader closure remain incomplete |
| Pip security candidate | PR #37 merged at `4946de513a9760aa7b52f7646738f5dbbc87e108`; main verify/audit and Windows runs `39675427347`, `39675427212`, `39675549133`, `39675693903` succeeded in their recorded scopes |
| Earlier synthetic attempt | [run 39675537530](https://github.com/zxc-1/xrr-fitter/actions/runs/39675537530), attempt 1 at `4946de5`, **FAIL**: `oxide-cap-14012` returned UNTRUSTED. Seven complete shards retained 193 outcomes; failed shard 4 retained four outcomes and no complete manifest. The other 23 outcomes were not retained. Aggregate failed on the missing manifest; release was skipped |
| Reflection-only synthetic attempt | [run 39716539704](https://github.com/zxc-1/xrr-fitter/actions/runs/39716539704), attempt 1 at `9abc7ef`, **FAIL**: `periodic-13018-n95` and `oxide-cap-14004` returned `insufficient_cluster_support`. Six complete shards and two partial shards retained 195 outcomes; 25 were missing. Failure sidecars retain both classifications and bootstrap failure rates of zero. These results remain historical failures after subsequent search repairs |

The baseline main run executed the ordinary engineering and distribution gates.
Tag-only statistical, candidate-readiness, identity and release jobs were skipped
by their configured conditions. A successful branch run does not satisfy those
release jobs. The integrated baseline test manifest was bound to source
`919ef67d0b9043bddb673048342c4c02c3773d96` with 7,263 nodes. The pip security
regressions added three nodes, collected from
`8277c58ac5aa51488ce3c2026c137ed6622b3959` with 7,266 nodes. Ten failure-diagnostic
regressions produced 7,276 nodes at `65765b579ea5db9177858276788a9c2351e65060`.
Six bounded-proposal regressions produced 7,282 nodes at
`bfc980bac3eb2f1d020b0b1e7f7833319c5a6cbc`. The current manifest adds 25 net
first-seed elite and residual-sensitivity regression nodes, freshly collected from
`2430c5ad3285b5fe102d712ecda45b6d4dd52e53` with 7,307 nodes and the unchanged
application lock digest. The release identity gate checks the committed test
tree, collection hash and source ancestry. The updated installer/build inputs
require fresh final-candidate evidence under the existing statistical policy;
the baseline runs above do not certify the updated candidate.

The failed attempt preserved the confidence assertion and warnings, but not its
classification reasons, candidates or bootstrap failure details. Static review
cannot distinguish the three possible UNTRUSTED triggers from those warnings.
The PR #38 diagnostic follow-up retains these already-computed inputs in a separate
failure sidecar, with controlled tests for spawn transport and persistence errors;
it does not change fitting or scientific thresholds, recover the lost result, or
turn the failed attempt into PASS. No additional scientific computation was
started for that diagnostic-retention change. The 197 retained outcomes are not an executed-fit
count: running workers can finish after another worker fails without their result
being consumed. Complete statistical and release acceptance remain unmet.

A subsequent controlled local replay on Python 3.12.13 reproduced
`oxide-cap-14012` with `insufficient_cluster_support`: only one of the four
final seeds found the materially better solution. The first three declared-start
paths had zero resolution width after clipping; its analytic width derivative
vanishes at zero. Reflecting the same sampled displacement inward recovered the
better solution within the original local budget. The bounded-proposal repair
now reflects excursions while preserving interior draws, seed streams, sigma,
counts and solver budgets. The unchanged case replay produced three agreeing
final seeds and passed output and recovery assertions with confidence
`CORRELATED`; bootstrap failures remained zero. This local diagnostic differs
from the historical runner's Python patch and concurrency. It does not replace
full 220-case acceptance or relabel the historical failed run. Existing completed
checkpoints retain their historical candidates; applying the repair requires a
new affected search, and a completed Stage-E checkpoint has no remaining search.

The subsequent first-seed repair admits a material E-0 improvement against the
best selectable full-data parent into the existing elite restart path. This fixed
the unchanged `oxide-cap-14004` diagnostic, but its original unit-space Gaussian
draw remained too large in sensitive residual coordinates for the long periodic
case. Only the additional elite proposal now contracts high-sensitivity coordinates
using the raw solver Jacobian's column RMS, with no new random draw or enlarged
per-path budget. Three original periodic elite draws then reconverged in 7, 7 and
6 local evaluations. The unchanged oxide and periodic cases then passed their
complete output and recovery diagnostics with confidence `CORRELATED`. Input
bytes, configuration, seeds, A-D candidates and the first E candidate matched the
respective earlier runs. These are diagnostic observations, not complete statistical acceptance. The new
candidate requires fresh exact-source engineering and full 220-case evidence;
neither earlier failed run certifies it. See the
[search and evidence policy](../architecture/statistical-verification.md) for the
noise, prior, work-count and checkpoint boundaries.

The old 0.2.4 assets predate the GUI/MCMC follow-ups and Pillow update. Preserve
their tag and identity. Build and verify the next version from one clean final
commit, then bind any compatible statistical evidence through the existing tools.
New statistical computation remains an explicit operation. Publishing the release
is separate from local package and identity verification.

Two older GUI limitations have follow-up evidence: the MCMC initialization fix
replayed the same 1,201-point case, seed and 128,000-by-8 sampling budget with
split-Rhat 1.0275–1.0749, minimum ESS about 718.16 and no diagnostic warnings; the two
recorded instrument boundary hits remain. The GUI menu lifetime fix also removed
the observed widget accumulation. These bounded results supersede the older
"Rhat 41.13" and menu-leak status; they do not certify every real-data case.

The retained external evidence directory `gui-followups-20261020-s44_1cbt`
contains `mcmc/full-replay.json`, `mcmc/final-initialization-equivalence.json`,
the before/after `gui/widgets-{baseline,fixed}/widgets.json` records, and
`windows/remote-39411965629/reports/gui-native/acceptance.json`. These are
historical follow-up results, not new candidate-wide acceptance.

Historical source snapshots and scientific experiment outputs remain recovery
evidence. They are not pending branches to merge wholesale. Move them only after
a separate backup destination and a successful restore check are available.

## Historical verdict — 2026-08-22

The following records the original R23 candidate. Its frozen R22 subsystem and
migration ledger were subsequently removed from the active source and retained on
`archive/r22-reference`. Its test counts and release wording describe that dated
candidate, not the current checkout. The `archive/r22-reference` branch no longer
exists; the last commit containing the complete subsystem,
`bde5147f0a97d5dd5c3949882f61f82f702f708c`, remains in `main` history.

| Scope | Verdict |
|---|---|
| Source-candidate automated gates | `PASS` |
| Synthetic statistical corpus | `PASS: 220/220; failed_case_ids=[]` |
| Frozen R22 equivalence | `PASS: 8/8 registered groups` |
| Isolated clean-snapshot rehearsal | `PASS: manifest + ledger + distribution + identity` |
| Real-data acceptance | `NOT_RUN: owner post-delivery acceptance` |
| Distribution | `GATED: clean exact-SHA branch and tag verification` |
| Release identity | `GATED: clean exact-SHA artifact and source binding` |
| Release | `DRAFT: five bound assets; owner publication remains separate` |

The canonical distribution and identity are produced only by the clean exact-SHA
release gates. The source-candidate verdict does not claim an owner real-data
verdict, and the GitHub Release remains a draft for owner review.

## 2026-08-22 audit delta

- Candidate classification now chooses the largest support cluster inside the
  equivalent-objective band before applying the objective tie-break. This
  prevents floating-point round-off from making a supported result
  `UNTRUSTED`; a materially better singleton remains untrusted.
- SLD reporting validates finite depth extents and adapts the reporting step to
  a bounded point budget. Long periodic stacks therefore fail explicitly or
  produce a finite, bounded diagnostic profile instead of an unbounded
  allocation.
- Project replacement now follows `fsync(file) -> replace -> fsync(directory)`
  where the platform supports directory synchronization. Windows resolver
  failures retain the resolver's stderr for diagnosis.
- Fresh locked-environment evidence for this delta: `quality` 186 passed,
  `tools` 448 passed, `unit` 1688 passed, `integration` 14 passed, `gui` 520
  passed, `spawn` 4 passed, `regression` 50 passed, and the statistical corpus
  `2 passed in 8510.99s (2:21:50)`. The corpus report retained its approved
  `220/220` result with no failed case IDs.

The delta does not change the owner-data, distribution, or release-identity
claims above. Those claims still require a clean exact-SHA run after the final
source and test manifest commit.

## Machine evidence

- Synthetic node:
  `tests/acceptance/test_synthetic_recovery_corpus.py::test_synthetic_recovery_corpus_meets_approved_thresholds`.
  Report schema `xrr-r23-synthetic-recovery-v1`; the test requires exactly 220
  fitted cases, `status=PASS`, and an empty failed-case list.
- Frozen-reference node:
  `tests/acceptance/test_r22_reference_equivalence.py::test_frozen_r22_reference_matches_all_registered_r23_groups`;
  records: `verification/r22/reference/manifest.json` and
  `verification/release-spec.json`.
- Runnable source modes are registered in `tools/verify_registry.py` and
  executed through `tools/verify.py`.
- The committed `verification/r23/tests.json` binds the final collected nodes
  to their source commit; the final migration ledger covers all 1563 frozen R22
  source nodes.
- Owner-data nodes:
  `tests/acceptance/test_real_data_workflows.py::test_real_data_workflows_produce_four_run_candidate_records`
  and
  `tests/acceptance/test_gui_real_data_workflows.py::test_gui_real_data_workflows_round_trip_owner_projects`.
  No `verification/approved-data/**` record exists before owner acceptance.
- Clean-HEAD artifact gates: `tools/verify.py distribution`,
  `tools/verify.py identity`, and `tools/verify.py release`.
