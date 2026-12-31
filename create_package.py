"""Script to generate a new Python package from a template directory."""

import os
import re
import shutil
import subprocess
from datetime import date

from methods.methods_get_parameters_from_ini_file import get_parameters_from_ini_file

# %% Inputs

parameters = get_parameters_from_ini_file(ini_file="template_inputs.ini")

# %% New Directory

# Path to the template directory
template_dir = "package_folder"
new_package_dir = f'../{parameters["project_package_name"]}'

# Copy the template directory to a new location
shutil.copytree(template_dir, new_package_dir)

# Rename the package folder (src layout: src/folder -> src/<package_name>)
old_folder = f'../{parameters["project_package_name"]}/src/folder'
new_folder = f'../{parameters["project_package_name"]}/src/' + parameters["package_name"]
os.rename(old_folder, new_folder)

# %% Updates the files


# Function to replace placeholders in a file
def replace_placeholders(_file_path: str, _placeholders: dict) -> None:
    """Replace placeholders in a file with the corresponding values."""
    try:
        with open(_file_path, encoding="utf-8") as file:
            content = file.read()
    except UnicodeDecodeError:
        return  # Skip binary files
    for placeholder, value in _placeholders.items():
        content = content.replace(placeholder, value)
    with open(_file_path, "w", encoding="utf-8") as file:
        file.write(content)


# Derive ruff's target-version from the required python version (">=3.12" -> "py312")
python_version_match = re.search(r"(\d+)\.(\d+)", parameters["python_version"])
if python_version_match:
    ruff_target_version = f"py{python_version_match.group(1)}{python_version_match.group(2)}"
else:
    ruff_target_version = "py312"
    print(
        f"WARNING: could not parse python_version '{parameters['python_version']}', "
        f"falling back to ruff target-version '{ruff_target_version}'."
    )


# Format required_packages as a TOML array for pyproject.toml
packages_str = parameters["required_packages"]
if packages_str and packages_str.strip():
    packages = [p.strip() for p in packages_str.split(",") if p.strip()]
    toml_packages = "\n".join(f'    "{p}",' for p in packages) + "\n"
else:
    toml_packages = ""

# Format the authors as a TOML table. An author without an address yields a name alone, and no author at
# all yields no key: an empty email would publish metadata reading "Name <>".
if parameters["author"]:
    author = parameters["author"]
    if parameters["email"]:
        author_entry = f'    {{name = "{author}", email = "{parameters["email"]}"}},'
    else:
        author_entry = f'    {{name = "{author}"}},'
    toml_authors = f"authors = [\n{author_entry}\n]\n"
else:
    toml_authors = ""

# Dictionary of placeholders to replace
placeholders = {
    "{{PACKAGE_NAME}}": parameters["package_name"],
    "{{PROJECT_NAME}}": parameters["project_package_name"],
    "{{LONG_DESCRIPTION}}": parameters["long_description"],
    "{{SHORT_DESCRIPTION}}": parameters["short_description"],
    "{{AUTHORS_TOML}}": toml_authors,
    "{{VERSION}}": parameters["python_version"],
    "{{RUFF_TARGET_VERSION}}": ruff_target_version,
    "{{DATE}}": date.today().strftime("%d/%m/%Y") + " (Initialization)",
    "{{REQUIRED_PACKAGES_TOML}}": toml_packages,
}


# Recursively find and update all files in the new package directory
for root, _dirs, files in os.walk(new_package_dir):
    for file_name in files:
        file_path = os.path.join(root, file_name)
        replace_placeholders(file_path, placeholders)

print(f"\nThe package '{parameters['package_name']}' has been successfully generated in {new_package_dir}.\n")

# %% Git Repository

# The package is generated locally and committed locally. Where it is then pushed, and under which
# account, is the project's own business.
os.chdir(new_package_dir)  # Change directory to the new package directory
subprocess.run(["git", "init"], check=True)  # Initialize a new git repository
subprocess.run(["git", "add", "."], check=True)  # Add all files to staging
subprocess.run(["git", "commit", "-m", "Initial commit"], check=True)  # Commit the changes
subprocess.run(["git", "branch", "-M", "master"], check=True)  # Rename the default branch

print(f"\nA new local Git repository has been initialized in {new_package_dir}.")
