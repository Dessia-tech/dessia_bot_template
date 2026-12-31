## dessia_bot_template

This repository provides a template for creating new Python packages. It includes all the necessary boilerplate code and directory structure to help you get started quickly and maintain consistency across your projects.


## Table of Contents

   - [Overview](#overview)
   - [Features](#features)
   - [Getting Started](#getting-started)
   - [Usage](#usage)
   - [Directory Structure](#directory-structure)
   - [Troubleshooting](#troubleshooting)
   - [Contact](#contact)


## Overview

**dessia_bot_template** is a streamlined tool designed to help developers quickly generate new Python packages by providing a pre-configured project structure. By simply filling out a configuration .ini file with essential package metadata, users can create a new package with all the necessary structure, including essential files like `pyproject.toml`, `README.md`, and tests.

This template simplifies the process of starting a new Python project, allowing you to focus more on coding and less on setup.


## Features

   - **Standardized `src/` Layout:**
    Automatically creates a well-organized directory structure following the modern Python `src` layout, ensuring your project is easy to navigate and adheres to Python best practices.

   - **`pyproject.toml` as Single Source of Truth:**
    All package metadata, dependencies, versioning, and tool configuration are defined in a single `pyproject.toml` file. No `setup.py` is needed.

   - **Automatic Versioning with Fallback:**
    Uses `setuptools_scm` to derive the package version from git tags. A `fallback_version` is configured to ensure wheel builds work even when git or `setuptools_scm` is unavailable (e.g. on client environments).

   - **`uv` Package Manager Support:**
    The generated package declares the `required-environments` the SDK wheels need, so `uv` resolves for Linux and Windows regardless of the machine it runs on.

    The resolution policy itself is deliberately kept out of the generated `pyproject.toml`, so the package stays usable by anyone holding the SDK wheels: where the packages are fetched from is the project's own setting, locally through the developer's `uv` or `pip` configuration, and in CI through whatever its jobs are given.

   - **Dependency Groups (PEP 735):**
    Development and test dependencies are managed via `[dependency-groups]`, natively supported by `uv`.

   - **Example Test Cases:**
    Includes a set of example test cases to get you started with testing your package. The `test.py` script runs unit tests through `pytest` and executes the scripts, with selective execution (`--unittests`, `--scripts`, `--modified-scripts`, `--coverage`), coverage reporting (text, HTML, XML, JSON) and JUnit reports for the CI test widget.

    Coverage measures the unit tests only. Scripts run without the coverage tracer, so the code they exercise does not count towards it — a script that fails still fails the job, but it contributes nothing to the percentage. The thresholds in `[coverage]` (`min_global_coverage`, `min_module_coverage`) default to 70 and 65 and should be read with that in mind.

   - **Customizable Package Metadata:**
    Easily customize your package's name, author information, descriptions, dependencies, and more through a configuration `.ini` inputs file.

   - **Python Version and Dependency Management:**
    Specify the required Python version and manage package dependencies directly from the configuration `.ini` inputs file. Dependencies are automatically formatted as a proper TOML array in `pyproject.toml`.

   - **Error Handling and Validation:**
    Built-in checks validate your input data, such as checking for valid package names, correctly formatted email addresses, and non-conflicting dependencies.

   - **Self-contained CI/CD, GitLab or GitHub:**
    `ci_platform` decides which pipeline the generated package carries: a `.gitlab-ci.yml`, a `.github/workflows/ci.yml`, or none at all. Both show the four steps worth having: the changelog is updated, pre-commit passes, the package builds, and the tests pass with coverage and JUnit reports. The build comes before the tests so that it still runs on a package whose dependencies are not reachable yet.

    The pipeline runs on the interpreter `python_version` asks for, so a package declaring `>=3.13` is not silently tested on 3.12.

   - **Built-in Documentation Support:**
    Automatically generates a basic `README.md` file based on your inputs, providing a starting point for your project documentation.


## Getting Started

1. **Prerequisites**

Before using this template, ensure you have the following installed:

- Python: Version 3.12 or later.
- Git: Version control system to manage your codebase — Optional.
- uv: Modern Python package manager — Optional but recommended (`pip install uv`).


2. **Installation**


Clone this template repository to your local machine:
```
git clone https://github.com/Dessia-tech/dessia_bot_template.git
cd dessia_bot_template
```


This template includes some Python dependencies for the script, install them:

```
pip install -r requirements.txt
```

## Usage

1. **Fill in the .ini Inputs File**

Open the file `template_inputs.ini`, and fill in the following fields:

   - **package_name**: This is the unique name of your Python package. It should be all lowercase and use underscores to separate words (e.g., my_package).
   - **short_description**: A concise summary of what your package does. This will appear in package listings and should be clear and to the point. Aim for one sentence.
   - **long_description**: A more detailed description of your package. This can be a few paragraphs long and should explain the package's features, use cases, and any important details. This will typically be included in the README.md file which can be updated after.
   - **required_packages**: A list of other Python packages that your package depends on. These dependencies will be automatically installed when your package is installed. List each package separated by a comma, or one per line when a requirement carries a comma of its own (`numpy>=1.0,<2`). Extras, upper bounds and environment markers are accepted.
   - **python_version**: The minimum version of Python that your package is compatible with. Specify the version in the format >= followed by the version number.
   - **author**: The name of the person or team responsible for maintaining the package - Optional. Left empty, the generated package declares no author.
   - **ci_platform**: The platform the package will be hosted on: `gitlab`, `github`, or empty for no pipeline at all - Optional.
   - **email**: The contact address of the person or team responsible for the package, monitored for support requests, questions and issues - Optional. Left empty, the generated package declares the author's name alone.


**Example:**

```
| Item             | Example                                                                         |
├──────────────────├─────────────────────────────────────────────────────────────────────────────|
| package_name     | my_package                                                                      |
| short_description| A package that does awesome things                                              |
| long_description | This package provides awesome features for awesome people.                      |
| required_packages| dessia_common>=1.0.11, volmdlr>=0.22.5, plot_data>=0.27.8                        |
| python_version   | >=3.12                                                                          |
| author           | My Team                                                                         |
| email            | contact@my-team.example                                                         |
| ci_platform      | gitlab                                                                          |
```

2. **Run the Script**

After filling in the `.ini` inputs file, run the `create_package.py` script to generate your new package:

```
python3 create_package.py
```

The script will:

   - Create a new directory for your package.
   - Populate it with the necessary files (e.g., `pyproject.toml`, `README.md`, the CI configuration, etc.).
   - Format your dependencies as a proper TOML array in `pyproject.toml`.

3. **After Generation**

Once the package directory is created, install the dependencies with `uv`:

```bash
cd ../MyPackage
uv sync
```


## Directory Structure

Here's an overview of the directory structure provided by this template:

```
MyPackage/
├── src/
│   └── my_package/               # Main source code directory
│       ├── __init__.py           # Initialize your package
│       ├── module_1.py           # Example module 1
│       └── module_2.py           # Example module 2
├── scripts/                      # Directory for utility scripts related to the package
│   ├── script_1.py               # Utility script 1
│   └── script_2.py               # Utility script 2
├── apps/                         # Directory for the project's AI Apps
│   └── app_1.py                  # AI App 1
├── tests/                        # Directory for unit tests
│   ├── __init__.py               # Initialize test package
│   └── test_example.py           # Example test file
├── CHANGELOG.md                  # Changelog for tracking changes
├── README.md                     # Main documentation file
├── pyproject.toml                # Single source of truth: metadata, dependencies, tools, uv config
├── test.py                       # Test runner: unit tests, scripts, coverage, JUnit reports
├── .gitlab-ci.yml                # CI pipeline, when ci_platform is gitlab
├── .github/workflows/ci.yml      # CI pipeline, when ci_platform is github
├── .gitignore                    # Git ignore rules
└── .pre-commit-config.yaml       # Pre-commit hooks configuration
```


## Troubleshooting

   - Git Repository Not Initialized:
     The script commits the generated files locally. If `git` is missing, or `user.name` and `user.email` are not set, it says so and leaves the files in place for you to commit yourself.

   - Package Name Conflicts:
     Be sure that the chosen package name does not already exist in your organization or on PyPI. So, consider choosing a different name to avoid conflicts.

   - Wheel Build Without Git:
     If `setuptools_scm` cannot detect the git version (e.g. on a client machine), the `fallback_version = "0.0.1"` defined in `pyproject.toml` will be used automatically.


## Contact

For any questions or issues, please open an issue on this repository.
