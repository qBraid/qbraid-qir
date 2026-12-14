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

- Added a `.github/CODEOWNERS` file designating @TheGupta2012 as code owner, matching the convention in `qBraid/qBraid` and `qBraid/pyqasm`. This declares ownership only; requiring code owner review is a separate branch protection setting, which stays off. ([#298](https://github.com/qBraid/qbraid-qir/pull/298))
- Added an OpenSSF Scorecard workflow that grades the repository's supply-chain practices, uploads the result to code scanning as SARIF, and publishes the score to the public Scorecard API. ([#300](https://github.com/qBraid/qbraid-qir/pull/300))
- PyPI releases now authenticate with trusted publishing (OIDC) instead of the long-lived `PYPI_API_TOKEN` repository secret. `publish.yml` and `pre-release.yml` request `id-token: write` so `pypa/gh-action-pypi-publish` mints a short-lived credential, and the action attaches PEP 740 attestations to files published after this merges. ([#299](https://github.com/qBraid/qbraid-qir/pull/299))
- Added a `notify-docs` job to the publish workflow. When a release reaches PyPI it sends a `package-released` event to `qBraid/docs`, which opens a pull request bumping its `versions.json` so this release's documentation moves from Latest into Stable. The job reads the published version from PyPI rather than the release tag, runs with `continue-on-error`, and skips when `DOCS_DISPATCH_TOKEN` is absent, so it can never fail or block a release. Matches qBraid/pyqasm#443. ([#305](https://github.com/qBraid/qbraid-qir/pull/305))
- Hardened the GitHub Actions workflows for the OpenSSF Scorecard and CodeQL alerts. Every action is pinned to a commit SHA. Every workflow declares least-privilege `GITHUB_TOKEN` permissions. Workflow tools install from hash-locked files in `.github/requirements/`, and a grouped weekly Dependabot PR updates them. Matches qBraid/pyqasm#463. ([#310](https://github.com/qBraid/qbraid-qir/pull/310))
- Removed the `docker/linux-amd64` folder. No workflow built or published its `qbraid/qir-runner` image, which was last pushed in October 2024, and its Dockerfile cloned qir-runner with no version pin. `tox.ini` and `CONTRIBUTING.md` no longer pass `docker` to the linters and header checks. ([#322](https://github.com/qBraid/qbraid-qir/pull/322))

### 📜  Documentation

- Added `SECURITY.md` documenting the supported version range and a private vulnerability disclosure path via GitHub Security Advisories. ([#296](https://github.com/qBraid/qbraid-qir/pull/296))

### 🐛  Bug Fixes

- Fixed `qasm3_to_qir` recording output for results no measurement ever wrote. Recording iterated over qubits, so an unmeasured circuit declared `required_num_results=0` yet read back one result per qubit, and `qir-runner` reported that uninitialised state as a measurement outcome — a Bell state came back as `{"01": 1000}` instead of failing. It also read the wrong registers when a program declared more classical bits than it measured: given `bit[4] c; bit[4] c0; measure q -> c0;`, it recorded the untouched `c` (results 0-3) and discarded the measurement (results 4-7). Recording now follows the result ids an `mz` wrote, for both the base and adaptive profiles. ([#294](https://github.com/qBraid/qbraid-qir/pull/294))
- Fixed `qasm3_to_qir` raising a bare `AssertionError` (with an empty message) for programs that address physical qubits, e.g. `h $0;`. Physical qubits are valid OpenQASM 3 and are what Qiskit emits when a circuit is transpiled against a backend (`qasm3.dumps(transpile(circuit, backend))`), but they survive unrolling as plain `Identifier` nodes rather than `IndexedIdentifier`, which the visitor assumed. They now lower to the QIR qubit of the same index (`$3` is qubit 3), and the entry point declares enough qubits to cover the highest index used. Operands the visitor cannot lower now raise `Qasm3ConversionError` with a message instead of an empty `AssertionError`. ([#290](https://github.com/qBraid/qbraid-qir/pull/290))
- Fixed the cudaq→squin tests (`test_bell_state`, `test_ghz_state`) failing under the typed-pointer pyqir (0.11.x) CI leg. cudaq 0.15+ emits opaque-pointer QIR (QIR 2.0) that only pyqir 0.12+ can parse, so these tests are now gated on `pyqir_uses_opaque_pointers()`. ([#292](https://github.com/qBraid/qbraid-qir/pull/292))

### ⬇️  Dependency Updates

- Updated `pyqasm` requirement from `>=0.4.0,<1.1.0` to `>=1.0.4,<1.1.0`, which is the first release that preserves physical qubits in `reset` statements rather than rewriting them to the internal pulse register.  ([#290](https://github.com/qBraid/qbraid-qir/pull/290))
- Bumped `actions/checkout` from 6 to 7 ([#289](https://github.com/qBraid/qbraid-qir/pull/289))
- Updated `pyqasm` requirement from `>=1.0.4,<1.1.0` to `>=1.3.0,<1.4.0`. pyqasm 1.3.0 treats qubit ranges as inclusive, as the OpenQASM 3 spec requires, so `q[0:2]` now selects three qubits instead of two. The QASM fixtures now use inclusive endpoints and also cover discrete index sets. ([#306](https://github.com/qBraid/qbraid-qir/pull/306))
- Updated `pyqasm` requirement from `>=1.3.0,<1.5.0` to `>=1.4.0,<1.5.0`. pyqasm 1.4.0 supports `ctrl @` on any single-qubit standard gate, so `ctrl @ ctrl @ z` converts instead of raising `ValidationError`. ([#319](https://github.com/qBraid/qbraid-qir/pull/319))

### 👋  Deprecations

## Past releases

Release notes for earlier versions are published on the [Releases](https://github.com/qBraid/qbraid-qir/releases) page.