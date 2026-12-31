"""Functions to get parameters from an ini file."""

import configparser

from .methods_check_inputs import (
    check_pypi_package_name,
    validate_ci_platform,
    validate_email,
    validate_package_name,
    validate_python_version,
    validate_required_packages,
)


def read_config_to_dict(file_path: str) -> dict:
    """Read a configuration file and returns its contents as a dictionary, excluding the 'DOCUMENTATION' section."""
    config = configparser.ConfigParser()
    config.read(file_path)

    config_dict = {}

    for section in config.sections():
        if section != "DOCUMENTATION":
            for key, value in config[section].items():
                config_dict[key] = value.strip()

    return config_dict


def get_parameters_from_ini_file(ini_file: str) -> dict:
    """Get the parameters from an ini file."""
    parameters = read_config_to_dict(ini_file)

    # A key the file does not carry at all behaves like one left empty. People delete a line as
    # readily as they blank it, and an .ini written before a key existed has to keep working.
    for key in (
        "package_name",
        "short_description",
        "long_description",
        "python_version",
        "author",
        "email",
        "ci_platform",
        "required_packages",
    ):
        parameters.setdefault(key, "")

    # %% Package name

    package_name = parameters["package_name"]
    validate_package_name(package_name)
    check_pypi_package_name(package_name)

    project_package_name = "".join(x.title() for x in package_name.split("_"))
    parameters["project_package_name"] = project_package_name

    # %% Short description

    if not parameters["short_description"]:
        parameters["short_description"] = "A Specific python package for a technological issue."

    # %% Long description

    if not parameters["long_description"]:
        parameters["long_description"] = (
            "A Python package using DessiA SDK tools and coding guidelines (https://documentation.dessia.io)"
        )

    # %% Python version

    version = parameters["python_version"]
    if not version:
        parameters["python_version"] = ">=3.12"
    else:
        validate_python_version(version)

    # %% Author and e-mail

    # Both are left as given, empty included: the generated pyproject then carries a name alone, or no
    # authors key at all, rather than a Dessia identity the author never chose.
    contact = parameters["email"]
    if contact:
        validate_email(contact)

    # %% CI platform

    ci_platform = parameters["ci_platform"]
    if ci_platform:
        validate_ci_platform(ci_platform)

    # %% Required packages

    required_packages = parameters["required_packages"]
    if not required_packages:
        # Written back as a comma-separated string: create_package.py splits this value on commas.
        parameters["required_packages"] = "dessia_common>=1.0.11, volmdlr>=0.22.5, plot_data>=0.27.8"
    else:
        validate_required_packages(required_packages)

    return parameters
