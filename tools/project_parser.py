
import re


FILE_HEADER_PATTERN = re.compile(
    r"^\s*\*{0,2}\s*FILE:\s*(.+?)\s*\*{0,2}\s*$",
    re.IGNORECASE
)


def clean_content(content):
    """Remove Markdown code fences around generated file content."""

    content = content.strip()

    # Remove opening code fence, including optional language label.
    content = re.sub(
        r"^```[a-zA-Z0-9_+-]*[ \t]*\n?",
        "",
        content
    )

    # Remove closing code fence.
    content = re.sub(
        r"\n?```[ \t]*$",
        "",
        content
    )

    return content.strip()


def parse_project(generated_text):
    """
    Parse generated FILE sections into a dictionary.

    Example:
        FILE: calculator.py
        def add(a, b):
            return a + b

    Returns:
        {
            "calculator.py": "def add(a, b):\n    return a + b"
        }
    """

    files = {}

    if not isinstance(generated_text, str):
        return files

    if not generated_text.strip():
        return files

    generated_text = generated_text.replace("\r\n", "\n")
    generated_text = generated_text.replace("\r", "\n")

    current_file = None
    current_content = []

    def save_current_file():
        nonlocal current_file, current_content

        if current_file is None:
            return

        content = clean_content(
            "\n".join(current_content)
        )

        if content:
            files[current_file] = content

    for line in generated_text.split("\n"):

        match = FILE_HEADER_PATTERN.match(line)

        if match:
            save_current_file()

            current_file = match.group(1).strip().strip("*").strip()
            current_content = []

            if not current_file:
                current_file = None

        elif current_file is not None:
            current_content.append(line)

    # Save the final file.
    save_current_file()

    return files


# =========================================================
# Parser Tests
# =========================================================

if __name__ == "__main__":

    test_project = """
**FILE: calculator.py**
```python
def add(a, b):
    return a + b
```

FILE: cli.py
```python
from calculator import add

print(add(2, 3))
```

FILE: gui.py
print("GUI")
"""

    project_files = parse_project(test_project)

    print("PROJECT PARSER TEST")
    print("===================")

    for file_path, content in project_files.items():
        print(f"\nFILE: {file_path}")
        print("CONTENT:")
        print(content)
        print("-" * 40)

    print(f"\nTOTAL FILES: {len(project_files)}")

    assert len(project_files) == 3
    assert "def add(a, b):" in project_files["calculator.py"]
    assert "print(add(2, 3))" in project_files["cli.py"]
    assert 'print("GUI")' in project_files["gui.py"]

    print("\nALL PARSER TESTS PASSED!")
