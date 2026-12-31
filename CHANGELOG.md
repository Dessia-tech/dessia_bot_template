# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [v4.0.0] - 31/12/2026

The template now serves partners and training only: nothing it generates requires access to
infrastructure the reader does not have.

### Added

- `ci_platform` input: the generated package carries a `.gitlab-ci.yml`, a
  `.github/workflows/ci.yml`, or no pipeline at all
- Both pipelines show four steps and nothing else: changelog updated, pre-commit, build, tests
  with coverage and JUnit reports. The build runs ahead of the tests, so it stays visible on a
  package whose dependencies are not reachable yet
- `apps/` folder in the generated package, so the README's AI Apps section points at a directory
  that exists

### Changed

- `author` and `email` are optional and ship empty. An empty author yields no `authors` key at
  all, rather than attributing the package to a team the author never chose
- Values from the inputs are escaped before they reach `pyproject.toml`: a quote in a description
  used to produce a file no TOML parser accepts, while the script reported success
- `required_packages` is read by the library pip and uv use, so extras, upper bounds, environment
  markers and dotted names are accepted. Requirements may be listed one per line
- A missing git identity, a deleted `.ini` key and an existing target directory are reported
  instead of raising a traceback
- The PyPI name check has a timeout and no longer decides the outcome
- Generated files keep the template's line endings, so the same inputs produce the same bytes on
  Windows and on Linux
- The pipeline runs on the interpreter `python_version` asks for, instead of a hard-coded 3.12
- The changelog check compares against the point where the branch left the target branch. The
  first-parent heuristic it replaces was wrong on GitLab merge request pipelines, in both
  directions, and a git failure is now reported as one
- The generated GitHub workflow declares `permissions: contents: read`, and reads the pull
  request's base branch through the environment rather than expanding it into a shell script
- The test job is three lines again: `pip install --upgrade pip`, `pip install -e . --group test`,
  `python test.py`
- `test.py` measures coverage through the interpreter running it, not the `coverage` the PATH
  offers, and says so when it measured no statements instead of reporting 100%
- `tomli` is declared below Python 3.11, where `test.py` falls back to it

### Removed

- Any package index declaration from the generated pipelines: the choice of store, and its
  privacy, is left to the project
- The CI built on a shared, access-restricted set of job templates, which a project without
  access could not even start
- The `package_url` input, with the `git remote add` and `git push` it drove
- The GitLab issue and merge request templates, and the pointer to an internal user guide


## [v3.0.0] - 09/10/2026

### Added

- `src/` layout, with `pyproject.toml` as the single source of truth: full `[project]` section,
  `[dependency-groups]` (PEP 735) with a `test` group, `setuptools_scm` with a fallback version, and the
  ruff, pytest and coverage configuration
- `[tool.uv]` configuration with the `required-environments` the SDK wheels need
- CI from a shared set of job templates: changelog, pre-commit, test and wheel jobs are now `extends:`
  of those templates

### Changed

- New defaults: Python `>=3.12`, `dessia_common>=1.0.11`, `volmdlr>=0.22.5`, `plot_data>=0.27.8`, and current
  pre-commit hooks. Ruff's `target-version` is derived from `python_version` instead of being hardcoded
- `test.py` is a shared runner, minus the doc build: unit
  tests run through `pytest`, execution is selective (`--unittests`, `--scripts`, `--modified-scripts`,
  `--coverage`), and JUnit reports feed the merge request test widget
- **Coverage measures the unit tests only.** Scripts run without the coverage tracer, so the code they exercise
  no longer counts; default thresholds drop to `min_global_coverage = 70` / `min_module_coverage = 65`
- The merge request job runs `test.py --unittests --coverage --scripts`: every test and every script, on every
  push, blocking
- `create_package.py` follows the src layout and formats dependencies as a TOML array
- READMEs brought back in line with the template, and `tests/test_exemple.py` renamed to `tests/test_example.py`

### Fixed

- An empty `required_packages` falls back to the default dependencies, instead of generating a package with none
- `test.py --modified-scripts` skips, and names, a script that is in the diff but absent from the working tree
- Binary files are skipped when replacing placeholders

### Removed

- `setup.py`: `pyproject.toml` alone builds and installs the package
- The `uv` resolution policy from the generated `pyproject.toml` -- indexes, `prerelease`, `exclude-newer` and
  its per-package exemptions: all four describe an environment rather than the package, and come from the CI
  or from the developer's own `uv` configuration, so a generated package stays usable without access to any
  particular registry
- The `check_mr_approval` CI job: approval is enforced by the project's own GitLab settings


## [v2.0.0] - 04/05/2026

### Added

- Add error handling for Git repository initialization and push operations, providing clearer feedback on GitLab access and permission issues
- Check merge request approvals during CI

### Changed

- Use modern PEP 517-compliant commands for building wheels
- Add guidance comments to README template sections

### Fixed

- Enhance URL handling to support various formats and types


## [v2.0.0-rc.2] - 26/11/2024

### Added

- Set up the remote repository to the new local Git repository
- Add CI trigger on tag push for dist build
- Update files extensions to skip in codespell

### Fixed

- Remove numpy dependency in unit tests


## [v2.0.0-rc.1] - 11/10/2024

### Added

- `template_inputs.ini` file for configuring new package inputs
- `create_package.py` script to generate new Python packages from a template directory
- `pyproject.toml` file for project metadata, dependencies, and tool-specific settings
- New directory structure:
    -  `my_package/`: Main source code directory
    -  `scripts/`: Directory for utility scripts
    -  `tests/`: Directory for unit tests
    -  `CHANGELOG.md` File for tracking changes
    -  `README.md`: Main documentation file
    -  `setup.py`: Installation and package metadata
    -  `pyproject.toml`: Configuration file defining project metadata, dependencies, and tool-specific settings
    -  `test.py`: Script for running unittests and scripts with coverage
    -  `.gitlab/`: GitLab configuration files and templates
    -  `.gitlab-ci.yml`: File for GitLab CI/CD pipeline configuration
    -  `.gitignore`: File for Git ignore rules
    -  `.pre-commit-config.yaml`: File for pre-commit hooks configuration
- New tools for code quality checking and improving

### Changed

- Updated `README.md` with new project information and structure
- Reorganized project structure for better maintainability

### Removed

- Delete unused files that are no longer needed for the project:
    - pep8, .pylintrc, ci_tests.py, coverage.py, python.gitignore, quickstart.py, setup_template.py, templates.py


## [v1.0.0] - 02/10/2023

### Changed

- Update README.md

## [v0.1.0] - 07/01/2021

### Added

- Add quickstart.py


## [v0.0.1] - 22/10/2020 (Initialization)
