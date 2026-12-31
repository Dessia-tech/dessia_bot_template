"""This module contains functions to check the validity of the inputs provided by the user."""

import re
from http import HTTPStatus

import requests


def validate_package_name(name: str) -> None:
    """Check if the package name follows Python naming conventions."""
    if not name:
        raise ValueError("\nYou need to add a 'Package name'")

    if not re.match(r"^[a-z_][a-z0-9_]*$", name):
        raise ValueError(
            f"Invalid package name '{name}'. Package names must start with a letter or underscore and contain only lowercase letters, numbers, and underscores. Single and double quotes and double are not authorized."
        )


def check_pypi_package_name(name: str) -> None:
    """Check if the package name already exists on PyPI."""
    response = requests.get(f"https://pypi.org/pypi/{name}/json")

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


def validate_ci_platform(platform: str) -> None:
    """Validate the CI platform."""
    if platform not in {"gitlab", "github"}:
        raise ValueError(
            f"Invalid ci_platform '{platform}'. Use 'gitlab', 'github', or leave it empty for no pipeline."
        )


def validate_required_packages(packages: str) -> None:
    """Validate the format of required packages and versions."""
    if packages:
        for package in packages.split(","):
            if not re.match(r"^[a-zA-Z0-9_-]+(==|>=|<=|~=)?[0-9.]*$", package.strip()):
                raise ValueError(f"Invalid package requirement '{package}'. Ensure correct formatting.")
