"""Script to generate a new Python package from a template directory."""

import os
import re
import shutil
import subprocess
from datetime import date

from methods.methods_check_inputs import split_requirements
from methods.methods_get_parameters_from_ini_file import get_parameters_from_ini_file

# %% Inputs

parameters = get_parameters_from_ini_file(ini_file="template_inputs.ini")

# %% New Directory

# Path to the template directory
template_dir = "package_folder"
new_package_dir = f'../{parameters["project_package_name"]}'

# Refuse an existing directory by name rather than through copytree's FileExistsError, which says
# nothing about what to do next.
if os.path.exists(new_package_dir):
    raise SystemExit(f"\n{new_package_dir} already exists.\nRemove it, or choose another package_name, and run again.")

# Copy the template directory to a new location
shutil.copytree(template_dir, new_package_dir)

# Rename the package folder (src layout: src/folder -> src/<package_name>)
old_folder = f'../{parameters["project_package_name"]}/src/folder'
new_folder = f'../{parameters["project_package_name"]}/src/' + parameters["package_name"]
os.rename(old_folder, new_folder)

# Install the pipeline the chosen platform reads, and drop the others. A GitHub workflow sitting in
# a GitLab project is dead weight someone eventually tries to make work; an empty ci_platform leaves
# the package with no pipeline at all, which is what a training package wants.
ci_dir = os.path.join(new_package_dir, "ci")
ci_files = {
    "gitlab": ("gitlab-ci.yml", ".gitlab-ci.yml"),
    "github": ("github-workflow.yml", os.path.join(".github", "workflows", "ci.yml")),
}
if parameters["ci_platform"]:
    source, destination = ci_files[parameters["ci_platform"]]
    destination = os.path.join(new_package_dir, destination)
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.move(os.path.join(ci_dir, source), destination)
shutil.rmtree(ci_dir)

# %% Updates the files


# Function to replace placeholders in a file
def replace_placeholders(_file_path: str, _placeholders: dict) -> None:
    """Replace placeholders in a file with the corresponding values."""
    # newline="": every file is rewritten, placeholder or not, and the default would translate
    # the template's line endings to the host's. A package generated on Windows would then differ
    # from the same package generated on Linux, byte for byte, in every file.
    try:
        with open(_file_path, encoding="utf-8", newline="") as file:
            content = file.read()
    except UnicodeDecodeError:
        return  # Skip binary files
    for placeholder, value in _placeholders.items():
        content = content.replace(placeholder, value)
    with open(_file_path, "w", encoding="utf-8", newline="") as file:
        file.write(content)


def toml_escape(value: str) -> str:
    """Escape a value so it can go inside a TOML basic string."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    # A raw control character is not valid in a TOML basic string either.
    return "".join(char if char >= " " else f"\\u{ord(char):04x}" for char in escaped)


# Derive from the required python version both ruff's target-version (">=3.12" -> "py312") and the
# interpreter the pipeline runs on (">=3.12" -> "3.12"), so the CI never tests a version the package
# does not claim to support.
python_version_match = re.search(r"(\d+)\.(\d+)", parameters["python_version"])
if python_version_match:
    ci_python_version = f"{python_version_match.group(1)}.{python_version_match.group(2)}"
else:
    ci_python_version = "3.12"
    print(
        f"WARNING: could not parse python_version '{parameters['python_version']}', "
        f"falling back to Python '{ci_python_version}' for ruff and the pipeline."
    )
ruff_target_version = "py" + ci_python_version.replace(".", "")


# Format required_packages as a TOML array for pyproject.toml
packages = split_requirements(parameters["required_packages"])
if packages:
    toml_packages = "\n".join(f'    "{toml_escape(p)}",' for p in packages) + "\n"
else:
    toml_packages = ""

# Format the authors as a TOML table. An author without an address yields a name alone, and no author at
# all yields no key: an empty email would publish metadata reading "Name <>".
if parameters["author"]:
    author = toml_escape(parameters["author"])
    if parameters["email"]:
        author_entry = f'    {{name = "{author}", email = "{toml_escape(parameters["email"])}"}},'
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
    "{{CI_PYTHON_VERSION}}": ci_python_version,
    "{{DATE}}": date.today().strftime("%d/%m/%Y") + " (Initialization)",
    "{{REQUIRED_PACKAGES_TOML}}": toml_packages,
}


# Free text reaches pyproject.toml inside a TOML basic string, where an unescaped quote or
# backslash produces a file no parser accepts -- and the package then installs nowhere. The same
# values go into Markdown untouched, so the escaping is applied per file rather than globally.
toml_placeholders = dict(placeholders)
toml_placeholders["{{SHORT_DESCRIPTION}}"] = toml_escape(parameters["short_description"])

# Recursively find and update all files in the new package directory
for root, _dirs, files in os.walk(new_package_dir):
    for file_name in files:
        file_path = os.path.join(root, file_name)
        replace_placeholders(file_path, toml_placeholders if file_name.endswith(".toml") else placeholders)

print(f"\nThe package '{parameters['package_name']}' has been successfully generated in {new_package_dir}.\n")

# %% Git Repository

# The package itself is written by now. A machine with no git, or with no configured identity --
# a fresh laptop, a training VM -- would otherwise end on a traceback, and the directory left
# behind would block the next attempt. Report what is left to do instead.
package_dir_from_here = os.path.abspath(new_package_dir)
os.chdir(new_package_dir)  # Change directory to the new package directory
try:
    subprocess.run(["git", "init"], check=True)  # Initialize a new git repository
    subprocess.run(["git", "add", "."], check=True)  # Add all files to staging
    subprocess.run(["git", "commit", "-m", "Initial commit"], check=True)  # Commit the changes
    subprocess.run(["git", "branch", "-M", "master"], check=True)  # Rename the default branch
except (subprocess.CalledProcessError, FileNotFoundError) as error:
    print(f"\nThe files are in place, but the git repository could not be initialized: {error}")
    print("Install git, or set user.name and user.email, then commit from that directory yourself.")
else:
    print(f"\nA new local Git repository has been initialized in {package_dir_from_here}.")
