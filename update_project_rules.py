import os

file_path = r'C:\Users\up\Documents\shortcode-builder\PROJECT.md'

with open(file_path, 'r') as f:
    content = f.read()

header = "# Project Context: GD Post Badge MCP Tool"
new_section = """
## Critical Rules
*   **Always use Python to write files.** Do not use `write_to_file` or `replace_file_content` directly.
"""

if "## Critical Rules" not in content:
    new_content = content.replace(header, header + new_section)
    with open(file_path, 'w') as f:
        f.write(new_content)
    print("Updated PROJECT.md with critical rules.")
else:
    print("Rules already present.")
