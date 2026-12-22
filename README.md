# XRR Fitter

XRR Fitter is a desktop application for fitting X-ray reflectivity (XRR)
measurements to layered thin-film structure models. It provides an interactive
PySide6 GUI with a filename-driven automatic fitting path, plus expert tools for
building structures, running global-then-local optimization, and quantifying
parameter uncertainty.

![XRR Fitter GUI](docs/images/gui-light-1280x760.png)

## Features

- Filename- and folder-driven initial structure construction, followed by
  user-triggered automatic fitting.
- Single-point fitting or same-import, same-physics joint refinement with
  point-local thickness and batch uniformity summaries.
- Optional, read-only four-step onboarding and a three-column workspace whose
  layout sizes and view selection are saved with the project.
- Interactive expert structure editor for layers, periodic stacks, gradients,
  and the substrate backing, with reflectivity and SLD-profile views.
- Global screening followed by local least-squares refinement with checkpointed,
  resumable fits.
- Explicit robust-log, known-sigma Gaussian, and raw-count Poisson objectives.
- Uncertainty analysis: bootstrap resampling, MCMC sampling, and parameter
  correlation diagnostics.
- Joint fitting across multiple datasets with shared parameters.
- Filename-driven batch fitting and deterministic project/export round-trips.

## Requirements

- Python 3.12 (`>=3.12,<3.13`)
- macOS on Apple Silicon (arm64)
- Apple Command Line Tools or Xcode (Clang, macOS SDK, `make`, `codesign`)

Runtime dependencies (numpy, scipy, periodictable, pandas, xlsxwriter,
matplotlib, orsopy, jsonschema, PySide6) are declared in `pyproject.toml` and
pinned in `requirements-macos-arm64-py312.lock`.

## Installation

Run the following command from a **clean Git checkout**. It creates an owned
external environment, builds and tests the Qt Cocoa fix, installs the verified
local dependency wheels, and installs the canonical application wheel without
resolving dependencies again. It prints the environment activation command.

```bash
bash -c 'set -euo pipefail; export PYTHONDONTWRITEBYTECODE=1 RUNNER_TEMP="${TMPDIR:-/tmp}"; JOB_ROOT=$(mktemp -d "$RUNNER_TEMP/xrr-macos-local.XXXXXXXX"); printf "Job: %s\n" "$JOB_ROOT"; python3.12 -m venv "$JOB_ROOT/venv"; python3.12 tools/macos_environment.py own --job-root "$JOB_ROOT"; PYTHON="$JOB_ROOT/venv/bin/python"; "$PYTHON" -m pip --isolated install --no-cache-dir --require-hashes --no-deps --only-binary=:all: -r tools/bootstrap-requirements.lock; "$PYTHON" -m pip --isolated install --force-reinstall --no-cache-dir --require-hashes --no-deps --only-binary=:all: -r tools/bootstrap-requirements.lock; CACHE_DIGEST=$("$PYTHON" tools/macos_environment.py key --trust-domain trusted | sed -n "s/^digest=//p"); "$PYTHON" tools/macos_environment.py setup --job-root "$JOB_ROOT" --cache-dir "$RUNNER_TEMP/xrr-macos-input-cache/$CACHE_DIGEST" --trust-domain trusted; "$PYTHON" tools/verify.py distribution --report-dir "$JOB_ROOT/reports/distribution" --artifact-dir "$JOB_ROOT/reports/distribution/artifacts"; "$PYTHON" tools/installed_sbom.py --manifest tools/package-manifests/macos-arm64-py312.json --wheel-dir "$JOB_ROOT/reports/packages/wheels" --pip-wheel "$JOB_ROOT/reports/refnx-inputs/inputs/pip-26.2.2-py3-none-any.whl" --refnx-build "$JOB_ROOT/reports/refnx-build/build.json" --qt-build "$JOB_ROOT/reports/qt-cocoa-build/build.json" --artifact-manifest "$JOB_ROOT/reports/distribution/artifact-manifest.json" --artifact-dir "$JOB_ROOT/reports/distribution/artifacts" --report-dir "$JOB_ROOT/reports/installed"; "$PYTHON" -m pip --isolated install --no-index --no-deps "$JOB_ROOT"/reports/distribution/artifacts/*.whl; printf "Activate: source %q\n" "$JOB_ROOT/venv/bin/activate"'
```

- Python dependencies remain pinned, including PySide6/Qt **6.11.2**. macOS uses
  a distinctly build-tagged arm64 Essentials wheel; installing the raw PyPI
  wheel instead would discard the Cocoa accessibility fix.
- The first run downloads pinned source/SDK/wheel inputs. Later runs reuse only
  verified original inputs and rebuild the native derivatives. Build stages are
  disposable; the printed job directory retains installation and audit reports.
- Keep environments and artifacts outside the checkout. Choose a persistent
  external `TMPDIR` when the environment must survive temporary-directory cleanup.
  The repository hygiene gate rejects generated `.venv`/`venv` directories.

See [the macOS Qt build contract](docs/macos-qt-cocoa.md) for provenance,
verification boundaries and patch maintenance.

## Usage

Launch the desktop shell:

```bash
xrr-fitter            # installed entry point
python -m xrr_fitter  # module entry point
python -m xrr_fitter --help
```

Sample projects and data live in `examples/` (`single-layer`,
`mo-si-periodic`).

### Automatic filename workflow

The final space-separated part of each filename stem declares finite film layers
from the substrate side to the surface side:

```text
<sample-id> <substrate-side-layer>+...+<surface-side-layer>.xy
```

For example, `P1 Zr.xy` declares one Zr film. The substrate defaults to Si. A
stack such as `P1 Si+Zr.xy`, whose substrate-side finite layer is itself Si,
prompts once per matching structure group for the actual substrate. A Si
substrate receives a 10 A SiO2 native-oxide layer unless the adjacent layer is
already exactly SiO2.

Select files or a folder (optionally recursively), review the import preview,
and confirm the valid datasets. They remain pending until you check the initial
structures and click **一键拟合** on the homepage (or **自动拟合** in its control panel).
In the default independent, non-advanced mode, a singleton physical signature
runs as a single fit; multiple datasets from the same import batch with the same
signature are prefit and jointly refined. Unknown material codes use a direct
effective-SLD model and report effective SLD/electron density, but do not invent
a mass density in g/cm3.

The standard result view reports per-point status and statistics membership as
well as layer and uniformity values. The optional **View ▸ Guidance mode** only
explains the four steps; finishing or skipping it returns to the homepage without
importing or fitting. The separate **显示高级选项** switch exposes expert parameters
and manual fitting controls; the header's guided/workspace switch does not enable
them. Result export is explicit in either mode; automatic fitting itself does not
export files.

### Fitting algorithm V2

Projects use algorithm `xrr-fit-v2-poisson-5`, objective version `2`, and project
schema `5`. Older algorithm, project, and checkpoint versions are rejected.
These scientific format identities are independent of the package version.

Choose the noise model in the fitting panel, through `api.set_fit_config`, or
explicitly on the CLI:

```bash
python -m xrr_fitter.cli.main fit project.xrrproj.json --noise-model gaussian --output fitted.xrrproj.json
```

- `robust_log` (default): exploratory robust log loss; intensity plus the
  stabilizing floor must be positive. Zero intensity can be valid.
- `gaussian`: every fitted row needs a known, finite, positive intensity
  standard deviation in the same units as the observation. Finite negative
  observations are allowed.
- `poisson`: unmerged, nonnegative integer **raw counts**, including zeros;
  normalized intensities, count rates, and background-subtracted values are
  not interchangeable with counts.

Omitting `--noise-model` keeps the project's saved mode. Changing the mode
invalidates old results and checkpoints without re-enabling excluded rows.
CLI mode requirements are written to stderr, leaving JSON progress on stdout.

Reports distinguish statistical covariance from search-start spread and retain
unavailable reasons. Robust loss-support profiles and fast exploratory
bootstrap samples are not labelled as 95% confidence intervals. Formal
bootstrap intervals require at least 200 successful samples. Joint Poisson
intervals use the recorded finite-sample content-assurance rank rule; other
bootstrap methods retain their declared percentile rule. Gaussian/Poisson
likelihood-ratio profiles additionally require the recorded regularity conditions.
Exported CSV, workbooks, JSON, and ORSO use the saved evidence and residual units
rather than recomputing uncertainty. See the
[V2 acceptance record](docs/acceptance/fitting-algorithm-v2.md) for the approved
scientific cases and their limits.

### Experimental resolution screening

The optional `grid-gh-v1` screen is off by default. Enable it for an independent
global fit with the following command.

```bash
python -m xrr_fitter.cli.main fit project.xrrproj.json --strategy global --experimental-resolution-screen --output screened.xrrproj.json
```

The output project remembers the choice. Omit the flag to inherit it or pass
`--no-experimental-resolution-screen` to turn it off. The corresponding
`FitConfig.resolution_screen` values are `"grid-gh-v1"` and `None`. Changing
the setting invalidates prior fit results and checkpoints.

Stages A, B and E can interpolate the ideal reflectivity at Gauss–Hermite
nodes on eligible monochromatic scans. This requires 600–2500 positive samples
uniformly spaced in log(q), a well-resolved peak shape, and relative q width
in (0, 0.1] without other broadening. The largest q gap must still allow six
samples per fringe estimated from the total film thickness. Each trial is
checked independently.
The review evidence records usage and reasons for exact evaluation.

At least eight distinct leaders, or all available candidates if fewer, are
protected for exact ranking alongside required and diverse starts. Screened
scores cannot seed the exact cache. Local and joint fitting, uncertainty
analysis, previews and saved results use the exact model. Screening can change
the search trajectory. Compare with the default fit before relying on a new
sample type.

## Release and acceptance status

As checked on 2026-12-05, the latest published release is
[`v0.2.5`](https://github.com/zxc-1/xrr-fitter/releases/tag/v0.2.5), published on
2026-10-23 from commit `377cf3b`. `v0.2.4` was published the same day as a
historical release with its original 2026-09-16 assets and does not contain the
0.2.5 fixes. Package builds and normal branch checks do not constitute a new
published release.

Owner-approved real-data acceptance has not been completed. macOS desktop and
Windows native-platform Qt checks have different input coverage; neither claims
unverified physical trackpad or desktop drag/drop behavior. The
[release acceptance record](docs/acceptance/r23-release-acceptance.md) tracks these
boundaries, the published 0.2.5 evidence, and the dated historical evidence.

## Public API

`xrr_fitter.api` is the only supported Python API. Everything else under
`xrr_fitter` is internal and may change without notice.

## Development

The verified installation above already includes the locked test tools. Activate
that environment before running the repository commands; no editable install is
needed by the verifier.

```bash
python tools/verify.py MODE      # quality | tools | unit | gui | integration | ...
python tools/check_radon.py      # complexity policy
```

`tools/verify.py` runs the repository's verification gates; the same gates run
in CI (`.github/workflows/verify.yml`). Architecture, dependency, and public-API
rules are enforced under `tests/architecture/`. See `AGENTS.md` for repository
conventions.

## Documentation

- `docs/user-guide.md` — end-user workflows
- `docs/algorithm.md` — fitting algorithm and physics
- `docs/architecture/r23-clean-break.md` — architecture and dependency graph
- `docs/acceptance/fitting-algorithm-v2.md` — V2 validation evidence and limits
- `docs/acceptance/r23-release-acceptance.md` — release status and acceptance scope
- `docs/acceptance/macos-desktop-2026-10-21.md` — macOS desktop input acceptance

## License

XRR Fitter is licensed under the MIT License. See [`LICENSE`](LICENSE).
