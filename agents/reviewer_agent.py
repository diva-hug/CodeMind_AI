
import os

from dotenv import load_dotenv
from groq import Groq


load_dotenv()

MODEL_NAME = "openai/gpt-oss-120b"


def get_groq_client():
    """Create Groq client only when review is requested."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Check your .env file."
        )

    return Groq(api_key=api_key)


def reviewer_agent(code: str, test_result: str) -> str:
    """
    Perform a final AI-powered software code review.
    """

    if not code or not code.strip():
        return """REVIEW STATUS: CHANGES REQUIRED

STRENGTHS:
- No project code was provided.

ISSUES:
- Project code is empty.

RECOMMENDATIONS:
- Provide valid project code for review.
"""

    if not test_result or not test_result.strip():
        test_result = "TEST RESULT: UNKNOWN - No test report provided."

    prompt = f"""
You are the Reviewer Agent in CodeMind AI.

Perform a concise final review of the generated Python project.

TEST RESULT:
{test_result}

PROJECT CODE:
{code}

Review only these areas:

1. Correctness
2. Code quality
3. Readability
4. Error handling
5. Security
6. Unnecessary complexity

IMPORTANT:

- Treat the Testing Agent report as the execution result.
- If tests failed, clearly mention that they failed.
- Do not claim that failed tests passed.
- If tests passed and no serious issue exists, use APPROVED.
- Do not invent problems.
- Do not report minor stylistic preferences as serious issues.
- Do not claim a bug without evidence in the code.
- Do not rewrite the code.
- Keep the review concise.
- Distinguish confirmed issues from recommendations.

Return ONLY:

REVIEW STATUS: APPROVED or CHANGES REQUIRED

STRENGTHS:
- strength 1
- strength 2

ISSUES:
- issue 1

RECOMMENDATIONS:
- recommendation 1
"""

    try:
        client = get_groq_client()

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior Python software "
                        "code reviewer. Be accurate, evidence-based "
                        "and concise."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            reasoning_effort="low",
            max_completion_tokens=600,
        )

        result = response.choices[0].message.content

        if not result or not result.strip():
            return """REVIEW STATUS: CHANGES REQUIRED

STRENGTHS:
- No review result was generated.

ISSUES:
- Reviewer Agent returned an empty response.

RECOMMENDATIONS:
- Retry the review.
"""

        return result.strip()

    except Exception as exc:
        return f"""REVIEW STATUS: REVIEW ERROR

STRENGTHS:
- Project code was received for review.

ISSUES:
- Review service error: {type(exc).__name__}

RECOMMENDATIONS:
- Check Groq API availability and configuration.
- Retry the review when the service is available.
"""


if __name__ == "__main__":

    print("Reviewer Agent loaded successfully.")
