# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Types of changes:
- `New Features`: for new features.
- `Improvements`: for improvements to existing functionality.
- `Documentation`: for any additions to documentation.
- `Bug Fixes`: for any bug fixes.
- `Dependency updates`: for any dependency changes
- `Deprecations` (optional): for soon-to-be removed features.

## [Unreleased]

### ➕  New Features

- Added the `Publish qBraid Lab environment` workflow (`publish-lab-env.yml`), run by hand for a released version. It builds a `qbraid-qir (vX.Y.Z)` Lab environment with every extra, smoke tests it, and publishes it on qBraid staging or production, as pyqasm does. ([#309](https://github.com/qBraid/qbraid-qir/pull/309))

### 🌟  Improvements

- Added a `notify-docs` job to the publish workflow. When a release reaches PyPI it sends a `package-released` event to `qBraid/docs`, which opens a pull request bumping its `versions.json` so this release's documentation moves from Latest into Stable. The job reads the published version from PyPI rather than the release tag, runs with `continue-on-error`, and skips when `DOCS_DISPATCH_TOKEN` is absent, so it can never fail or block a release. Matches qBraid/pyqasm#443. ([#305](https://github.com/qBraid/qbraid-qir/pull/305))
- Hardened the GitHub Actions workflows for the OpenSSF Scorecard and CodeQL alerts. Every action is pinned to a commit SHA. Every workflow declares least-privilege `GITHUB_TOKEN` permissions. Workflow tools install from hash-locked files in `.github/requirements/`, and a grouped weekly Dependabot PR updates them. Matches qBraid/pyqasm#463. ([#310](https://github.com/qBraid/qbraid-qir/pull/310))
- Removed the `docker/linux-amd64` folder. No workflow built or published its `qbraid/qir-runner` image, which was last pushed in October 2024, and its Dockerfile cloned qir-runner with no version pin. `tox.ini` and `CONTRIBUTING.md` no longer pass `docker` to the linters and header checks. ([#322](https://github.com/qBraid/qbraid-qir/pull/322))

### 📜  Documentation

### 🐛  Bug Fixes

- Fixed `qasm3_to_qir` recording output for results no measurement ever wrote. Recording iterated over qubits, so an unmeasured circuit declared `required_num_results=0` yet read back one result per qubit, and `qir-runner` reported that uninitialised state as a measurement outcome — a Bell state came back as `{"01": 1000}` instead of failing. It also read the wrong registers when a program declared more classical bits than it measured: given `bit[4] c; bit[4] c0; measure q -> c0;`, it recorded the untouched `c` (results 0-3) and discarded the measurement (results 4-7). Recording now follows the result ids an `mz` wrote, for both the base and adaptive profiles. ([#294](https://github.com/qBraid/qbraid-qir/pull/294))

### ⬇️  Dependency Updates

- Updated `pyqasm` requirement from `>=1.0.4,<1.1.0` to `>=1.3.0,<1.4.0`. pyqasm 1.3.0 treats qubit ranges as inclusive, as the OpenQASM 3 spec requires, so `q[0:2]` now selects three qubits instead of two. The QASM fixtures now use inclusive endpoints and also cover discrete index sets. ([#306](https://github.com/qBraid/qbraid-qir/pull/306))
- Updated `pyqasm` requirement from `>=1.3.0,<1.4.0` to `>=1.3.0,<1.5.0` ([#315](https://github.com/qBraid/qbraid-qir/pull/315))
- Updated `pyqasm` requirement from `>=1.3.0,<1.5.0` to `>=1.4.0,<1.5.0`. pyqasm 1.4.0 supports `ctrl @` on any single-qubit standard gate, so `ctrl @ ctrl @ z` converts instead of raising `ValidationError`. ([#319](https://github.com/qBraid/qbraid-qir/pull/319))
- Updated the `qbraid` test requirement in `requirements-test.txt` from `>=0.11.1,<0.12.0` to `>=0.13.0,<0.14.0` ([#307](https://github.com/qBraid/qbraid-qir/pull/307))
- Updated the `qbraid` test requirement in `requirements-test.txt` from `>=0.13.0,<0.14.0` to `>=0.13.1,<0.14.0` ([#317](https://github.com/qBraid/qbraid-qir/pull/317))
- Bumped `actions/upload-artifact` from 4.6.2 to 7.0.2 ([#311](https://github.com/qBraid/qbraid-qir/pull/311))
- Bumped `actions/download-artifact` from 7.0.0 to 8.0.2 ([#312](https://github.com/qBraid/qbraid-qir/pull/312))
- Bumped `actions/upload-pages-artifact` from 4.0.0 to 5.0.0 ([#313](https://github.com/qBraid/qbraid-qir/pull/313))
- Bumped `actions/setup-python` from 6.3.0 to 7.1.0 ([#314](https://github.com/qBraid/qbraid-qir/pull/314))

### 👋  Deprecations

## Past releases

Release notes for earlier versions are published on the [Releases](https://github.com/qBraid/qbraid-qir/releases) page.