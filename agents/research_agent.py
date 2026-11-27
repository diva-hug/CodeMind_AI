
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()


def research_agent(development_plan):

    # Step 1: Validate development plan
    if not development_plan or not development_plan.strip():
        raise ValueError("Development plan cannot be empty.")

    # Step 2: Check API key
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

    # Step 3: Initialize Groq client
    client = Groq(api_key=api_key)

    # Step 4: Create research prompt
    prompt = f"""
You are the Senior Technical Research Engineer
of CodeMind AI.

Your responsibility is to analyze the development plan
created by the Manager Agent and provide technical
recommendations to the Coding Agent.

DEVELOPMENT PLAN:
{development_plan}

Analyze the requirements and provide recommendations
using these sections:

1. RECOMMENDED TECHNOLOGIES
   - Identify suitable programming languages and frameworks.
   - Explain why each technology is appropriate.
   - Separate mandatory and optional technologies.

2. RECOMMENDED PROJECT STRUCTURE
   - Suggest folders and files.
   - Explain the responsibility of each important module.

3. IMPORTANT LIBRARIES
   - Recommend suitable libraries.
   - Explain their purpose.
   - Prefer standard libraries when sufficient.

4. IMPLEMENTATION APPROACH
   - Explain the development steps in logical order.
   - Describe how the components should work together.

5. IMPORTANT EDGE CASES
   - Identify invalid inputs and possible failures.
   - Mention security and error-handling concerns.

6. TESTING REQUIREMENTS
   - Recommend unit tests and integration tests.
   - Include normal cases, edge cases and failure cases.

7. TECHNICAL RISKS
   - Identify possible implementation challenges.
   - Suggest practical solutions.

IMPORTANT RULES:
- Do not write actual application code.
- Do not ignore the Manager Agent's requirements.
- Do not introduce unnecessary technologies.
- Keep recommendations practical and clear.
- Give the Coding Agent enough information to implement
  the application correctly.
"""

    # Step 5: Request technical research from Groq
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior software research engineer "
                        "who provides accurate, practical technical "
                        "recommendations to development teams."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=1800
        )

        # Step 6: Extract research result
        result = response.choices[0].message.content

        if not result:
            raise ValueError("Research Agent returned an empty response.")

        return result.strip()

    except Exception as e:
        raise RuntimeError(
            f"Research Agent failed: {e}"
        ) from e


# Standalone testing
if __name__ == "__main__":

    development_plan = """
    Build a Python calculator application.

    The application should support:
    - Addition
    - Subtraction
    - Multiplication
    - Division
    - Power
    - Square root
    - Percentage

    The application should have a GUI
    and automated tests.
    """

    try:
        result = research_agent(development_plan)

        print("\nRESEARCH AGENT OUTPUT:\n")
        print(result)

    except Exception as e:
        print(f"\nERROR: {e}")
