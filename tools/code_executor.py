
import os
import subprocess
import sys
import tempfile
from pathlib import PurePosixPath, PureWindowsPath

from tools.project_parser import parse_project


EXECUTION_TIMEOUT = 10
TEST_TIMEOUT = 15


def _normalize_path(path: str) -> str:
    """Normalize project paths to forward-slash format."""
    return path.replace("\\", "/")


def _is_safe_relative_path(path: str) -> bool:
    """Reject absolute paths, drive paths and directory traversal."""

    if not isinstance(path, str) or not path.strip():
        return False

    if "\x00" in path:
        return False

    normalized = _normalize_path(path.strip())

    posix_path = PurePosixPath(normalized)
    windows_path = PureWindowsPath(path)

    if posix_path.is_absolute():
        return False

    if windows_path.is_absolute() or windows_path.drive:
        return False

    if ".." in posix_path.parts:
        return False

    if not posix_path.parts:
        return False

    return True


def _find_entry_point(project_files: dict):
    """
    Find a runnable entry point.

    Priority:
    1. package/__main__.py
    2. main.py
    3. cli.py
    4. package/cli.py
    """

    normalized_files = {
        _normalize_path(path)
        for path in project_files
    }

    # 1. Package __main__.py
    package_main_files = sorted(
        path
        for path in normalized_files
        if len(path.split("/")) >= 2
        and path.endswith("/__main__.py")
    )

    if package_main_files:
        file_path = package_main_files[0]

        package_parts = file_path.split("/")[:-1]
        module_name = ".".join(package_parts)

        return {
            "command": [
                sys.executable,
                "-m",
                module_name,
            ],
            "entry_point": file_path,
        }

    # 2. Root main.py
    if "main.py" in normalized_files:
        return {
            "command": [
                sys.executable,
                "main.py",
            ],
            "entry_point": "main.py",
        }

    # 3. Root cli.py
    if "cli.py" in normalized_files:
        return {
            "command": [
                sys.executable,
                "cli.py",
            ],
            "entry_point": "cli.py",
        }

    # 4. Package cli.py
    package_cli_files = sorted(
        path
        for path in normalized_files
        if path.endswith("/cli.py")
    )

    for file_path in package_cli_files:

        package_parts = file_path.split("/")[:-1]

        init_file = (
            "/".join(package_parts)
            + "/__init__.py"
        )

        if init_file in normalized_files:

            module_name = ".".join(
                package_parts + ["cli"]
            )

            return {
                "command": [
                    sys.executable,
                    "-m",
                    module_name,
                ],
                "entry_point": file_path,
            }

    return None


def _run_unittest_tests(project_dir: str):
    """Run unittest discovery when a tests directory exists."""

    tests_directory = os.path.join(
        project_dir,
        "tests",
    )

    if not os.path.isdir(tests_directory):
        return None

    # Ensure tests directory is importable.
    init_file = os.path.join(
        tests_directory,
        "__init__.py",
    )

    if not os.path.exists(init_file):
        with open(
            init_file,
            "w",
            encoding="utf-8",
        ) as file:
            file.write("")

    return subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-t",
            ".",
        ],
        cwd=project_dir,
        capture_output=True,
        text=True,
        timeout=TEST_TIMEOUT,
    )


def _failure(error: str, output: str = "") -> dict:
    """Return a consistent failure result."""

    return {
        "status": "FAIL",
        "output": output,
        "error": error,
    }


def execute_python_project(generated_text: str):
    """
    Parse, validate, execute and test a generated Python project.

    Expected input format:

        FILE: main.py

        print("Hello")
    """

    # =========================================================
    # 1. VALIDATE INPUT
    # =========================================================

    if not isinstance(generated_text, str):
        return _failure(
            "Generated project must be a string."
        )

    if not generated_text.strip():
        return _failure(
            "Generated project is empty."
        )

    # =========================================================
    # 2. PARSE PROJECT
    # =========================================================

    try:
        project_files = parse_project(
            generated_text
        )

    except Exception as exc:
        return _failure(
            f"Project parsing failed: "
            f"{type(exc).__name__}: {exc}"
        )

    if not project_files:
        return _failure(
            "No project files found."
        )

    # =========================================================
    # 3. VALIDATE FILE PATHS
    # =========================================================

    for file_path in project_files:

        if not _is_safe_relative_path(file_path):
            return _failure(
                f"Unsafe file path: {file_path}"
            )

    # =========================================================
    # 4. CREATE TEMPORARY PROJECT
    # =========================================================

    try:

        with tempfile.TemporaryDirectory() as project_dir:

            # -------------------------------------------------
            # Write generated files
            # -------------------------------------------------

            for file_path, content in project_files.items():

                if not isinstance(content, str):
                    return _failure(
                        f"Invalid content for file: {file_path}"
                    )

                normalized = _normalize_path(
                    file_path
                )

                safe_path = os.path.normpath(
                    normalized
                )

                full_path = os.path.join(
                    project_dir,
                    safe_path,
                )

                os.makedirs(
                    os.path.dirname(full_path),
                    exist_ok=True,
                )

                with open(
                    full_path,
                    "w",
                    encoding="utf-8",
                ) as file:
                    file.write(content)

            # =================================================
            # 5. PYTHON SYNTAX VALIDATION
            # =================================================

            for file_path in sorted(project_files):

                normalized = _normalize_path(
                    file_path
                )

                if not normalized.lower().endswith(".py"):
                    continue

                syntax_result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "py_compile",
                        normalized,
                    ],
                    cwd=project_dir,
                    capture_output=True,
                    text=True,
                    timeout=EXECUTION_TIMEOUT,
                )

                if syntax_result.returncode != 0:

                    syntax_output = (
                        syntax_result.stdout
                        + syntax_result.stderr
                    ).strip()

                    return _failure(
                        f"Python syntax validation failed "
                        f"for {normalized}.",
                        syntax_output,
                    )

            # =================================================
            # 6. FIND ENTRY POINT
            # =================================================

            entry_point = _find_entry_point(
                project_files
            )

            if entry_point is None:
                return _failure(
                    "No runnable entry point found. "
                    "Expected package/__main__.py, "
                    "main.py, cli.py or package/cli.py."
                )

            command = entry_point["command"]
            entry_file = entry_point["entry_point"]

            # =================================================
            # 7. PREPARE CLI INPUT
            # =================================================

            input_data = None

            if entry_file.endswith("cli.py"):
                input_data = (
                    "2 + 3\n"
                    "/exit\n"
                )

            # =================================================
            # 8. EXECUTE APPLICATION
            # =================================================

            try:

                result = subprocess.run(
                    command,
                    cwd=project_dir,
                    input=input_data,
                    capture_output=True,
                    text=True,
                    timeout=EXECUTION_TIMEOUT,
                )

            except subprocess.TimeoutExpired:
                return _failure(
                    f"Application timed out after "
                    f"{EXECUTION_TIMEOUT} seconds. "
                    f"Entry point: {entry_file}"
                )

            project_output = (
                result.stdout
                + result.stderr
            ).strip()

            if result.returncode != 0:
                return _failure(
                    f"Application failed with exit code "
                    f"{result.returncode}. "
                    f"Entry point: {entry_file}",
                    project_output,
                )

            # =================================================
            # 9. RUN UNIT TESTS
            # =================================================

            try:

                test_result = _run_unittest_tests(
                    project_dir
                )

            except subprocess.TimeoutExpired:
                return _failure(
                    f"Unit tests timed out after "
                    f"{TEST_TIMEOUT} seconds.",
                    project_output,
                )

            test_output = ""

            if test_result is None:

                test_output = (
                    "UNIT TESTS: NOT RUN\n"
                    "No tests directory was found."
                )

            else:

                test_output = (
                    test_result.stdout
                    + test_result.stderr
                ).strip()

                if test_result.returncode != 0:

                    return _failure(
                        "Automated unit tests failed.",
                        (
                            project_output
                            + "\n\nUNIT TEST OUTPUT:\n"
                            + test_output
                        ).strip(),
                    )

                if not test_output:
                    test_output = (
                        "Unit test discovery completed "
                        "without output."
                    )

            # =================================================
            # 10. BUILD FINAL REPORT
            # =================================================

            output_parts = []

            output_parts.append(
                "APPLICATION OUTPUT:\n"
                + (
                    project_output
                    or "No output produced."
                )
            )

            output_parts.append(
                "UNIT TEST OUTPUT:\n"
                + test_output
            )

            return {
                "status": "PASS",
                "output": "\n\n".join(output_parts),
                "error": "",
            }

    except subprocess.TimeoutExpired:
        return _failure(
            "Project execution timed out."
        )

    except Exception as exc:
        return _failure(
            f"{type(exc).__name__}: {exc}"
        )


# =============================================================
# STANDALONE TEST
# =============================================================

if __name__ == "__main__":

    test_project = """
FILE: prime_checker/__init__.py

from .core import is_prime


FILE: prime_checker/core.py

def is_prime(n):

    if n < 2:
        return False

    if n == 2:
        return True

    if n % 2 == 0:
        return False

    divisor = 3

    while divisor * divisor <= n:

        if n % divisor == 0:
            return False

        divisor += 2

    return True


FILE: prime_checker/cli.py

from .core import is_prime


def main():

    number = 7

    if is_prime(number):
        print(f"{number} is prime")
    else:
        print(f"{number} is not prime")


if __name__ == "__main__":
    main()


FILE: tests/__init__.py


FILE: tests/test_core.py

import unittest

from prime_checker.core import is_prime


class TestPrime(unittest.TestCase):

    def test_prime(self):
        self.assertTrue(is_prime(7))

    def test_composite(self):
        self.assertFalse(is_prime(8))

    def test_two(self):
        self.assertTrue(is_prime(2))

    def test_one(self):
        self.assertFalse(is_prime(1))


if __name__ == "__main__":
    unittest.main()
"""

    result = execute_python_project(
        test_project
    )

    print("\n==============================")
    print("CODE EXECUTOR RESULT")
    print("==============================")

    print("\nSTATUS:")
    print(result["status"])

    print("\nOUTPUT:")
    print(result["output"])

    print("\nERROR:")
    print(result["error"])
