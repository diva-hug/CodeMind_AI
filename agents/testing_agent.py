
from tools.code_executor import execute_python_project


def testing_agent(project_code: str) -> str:
    """
    Execute the generated project and return a test report.
    No LLM or API calls are required.
    """

    if not project_code or not project_code.strip():
        return """TEST RESULT: FAIL

ISSUES:
- Empty project code provided.

TEST CASES:
- Project validation
"""

    try:
        execution_result = execute_python_project(project_code)

    except Exception as exc:
        return f"""TEST RESULT: FAIL

ISSUES:
- Testing infrastructure error: {type(exc).__name__}: {exc}

TEST CASES:
- Project execution
"""

    if not isinstance(execution_result, dict):
        return """TEST RESULT: FAIL

ISSUES:
- Invalid execution result returned by Code Executor.

TEST CASES:
- Project execution
"""

    status = str(
        execution_result.get("status", "")
    ).strip().upper()

    output = str(
        execution_result.get("output", "")
    ).strip()

    error = str(
        execution_result.get("error", "")
    ).strip()

    if status == "PASS":
        issues = "None detected during execution and available unit tests."

        return f"""TEST RESULT: PASS

ISSUES:
- {issues}

TEST CASES:
- Python syntax validation
- Application execution
- Automated unit tests

OUTPUT:
{output or "No program output."}
"""

    return f"""TEST RESULT: FAIL

ISSUES:
- {error or "Project execution or validation failed."}

TEST CASES:
- Python syntax validation
- Application execution
- Automated unit tests

OUTPUT:
{output or "No program output."}
"""


if __name__ == "__main__":

    print("Testing Agent loaded successfully.")
