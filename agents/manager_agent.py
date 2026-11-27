
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables from .env
load_dotenv()


def manager_agent(requirement):

    # Step 1: Validate user requirement
    if not requirement or not requirement.strip():
        raise ValueError("Software requirement cannot be empty.")

    # Step 2: Get API key
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Check your .env file.")

    # Step 3: Initialize Groq client
    client = Groq(api_key=api_key)

    # Step 4: Create manager prompt
    prompt = f"""
You are the Senior Software Engineering Manager
of CodeMind AI.

Your responsibility is to understand software requirements
and create a clear, practical development plan for the
AI development team.

USER REQUIREMENT:
{requirement}

Analyze the requirement carefully.

Return the development plan using these sections:

1. PROJECT GOAL
   - What problem should the software solve?
   - What should the application achieve?

2. MAIN TASKS
   - List the development tasks in logical order.
   - Explain the purpose of each task.

3. REQUIRED TECHNOLOGIES
   - Recommend suitable programming languages,
     libraries and frameworks.
   - Explain why they are needed.

4. PROJECT ARCHITECTURE
   - Identify the main components or modules.
   - Explain how they work together.

5. EXPECTED OUTPUT
   - Describe the final application.
   - Mention its important features.

6. DEVELOPMENT NOTES
   - Mention important requirements, edge cases
     and possible challenges.

Keep the plan practical, clear and relevant.
Do not recommend unnecessary technologies.
"""

    # Step 5: Send request to Groq
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an experienced software "
                        "engineering manager who creates "
                        "structured development plans."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=1500
        )

        # Step 6: Return manager plan
        result = response.choices[0].message.content

        if not result:
            raise ValueError("Manager Agent returned an empty response.")

        return result.strip()

    except Exception as e:
        raise RuntimeError(
            f"Manager Agent failed: {e}"
        ) from e


# Standalone testing
if __name__ == "__main__":

    requirement = "Create a Python calculator application"

    try:
        result = manager_agent(requirement)

        print("\nMANAGER AGENT OUTPUT:\n")
        print(result)

    except Exception as e:
        print(f"\nERROR: {e}")
