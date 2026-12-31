"""This module contains functions to check the validity of the inputs provided by the user."""

import re
from http import HTTPStatus

import requests
from packaging.requirements import InvalidRequirement, Requirement


def validate_package_name(name: str) -> None:
    """Check if the package name follows Python naming conventions."""
    if not name:
        raise ValueError("\nYou need to add a 'Package name'")

    if not re.match(r"^[a-z_][a-z0-9_]*$", name):
        raise ValueError(
            f"Invalid package name '{name}'. Package names must start with a letter or underscore and contain only lowercase letters, numbers, and underscores. Single and double quotes and double are not authorized."
        )


def check_pypi_package_name(name: str) -> None:
    """Warn if the package name already exists on PyPI."""
    # A courtesy check, so it never decides the outcome: a training room with no route to the
    # internet, or a proxy that accepts the connection and never answers, must not stop the
    # generation of a package that has nothing to do with PyPI.
    try:
        response = requests.get(f"https://pypi.org/pypi/{name}/json", timeout=5)
    except requests.RequestException as error:
        print(f"Note: could not check '{name}' against PyPI ({error}). Carrying on.")
        return

    if response.status_code == HTTPStatus.OK:
        print(f"Warning: The package name '{name}' already exists on PyPI. Consider choosing a different name.")


def validate_email(email: str) -> None:
    """Validate the email format."""
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        raise ValueError(f"Invalid email address '{email}'.")


def validate_python_version(version: str) -> None:
    """Validate the Python version format."""
    if not re.match(r"^>=?(\d+\.\d+)$", version):
        raise ValueError(f"Invalid Python version '{version}'. Example of a valid version: >=3.8.")


def split_requirements(packages: str) -> list:
    """Split the required_packages value into individual requirements.

    One per line when the value spans several lines, so that a single requirement may carry a
    comma of its own (``numpy>=1.0,<2``). Comma-separated otherwise, which is how one line reads.
    """
    separator = "\n" if "\n" in packages else ","
    return [item.strip() for item in packages.split(separator) if item.strip()]


def validate_requirement(requirement: str) -> None:
    """Validate one requirement against the syntax pip and uv read."""
    # Delegated rather than matched by hand: extras, upper bounds, environment markers and dotted
    # names are ordinary in a dependency list, and the expression that accepts all of them and
    # nothing else is the one the packaging library already carries.
    try:
        Requirement(requirement)
    except InvalidRequirement as error:
        raise ValueError(f"Invalid package requirement '{requirement}': {error}") from error


def validate_required_packages(packages: str) -> None:
    """Validate every required package."""
    for requirement in split_requirements(packages):
        validate_requirement(requirement)


def validate_ci_platform(platform: str) -> None:
    """Validate the CI platform."""
    if platform not in {"gitlab", "github"}:
        raise ValueError(
            f"Invalid ci_platform '{platform}'. Use 'gitlab', 'github', or leave it empty for no pipeline."
        )
