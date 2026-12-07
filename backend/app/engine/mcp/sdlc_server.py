"""Built-in SDLC MCP Server providing developer tools for agents."""

import json
import re
from typing import Any, Dict
from mcp.server.mcpserver import MCPServer

server = MCPServer("sdlc-tools")


@server.tool()
def validate_deliverable_structure(
    content: str,
    required_sections: list[str],
) -> dict:
    """Validate that a markdown deliverable contains all required section titles."""
    missing = []
    found = []
    for section in required_sections:
        # Search for header markdown matching section
        pattern = rf"^#+\s+.*{re.escape(section)}.*$"
        if re.search(pattern, content, re.MULTILINE | re.IGNORECASE):
            found.append(section)
        else:
            missing.append(section)

    return {
        "valid": len(missing) == 0,
        "found_sections": found,
        "missing_sections": missing,
    }


@server.tool()
def analyze_code_structure(code: str, language: str = "python") -> dict:
    """Analyze code to extract function names, classes, lines of code, and imports."""
    lines = code.splitlines()
    loc = len(lines)
    functions = []
    classes = []
    imports = []

    if language.lower() in ("python", "py"):
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("def "):
                fn_name = stripped.split("def ")[1].split("(")[0].strip()
                functions.append(fn_name)
            elif stripped.startswith("class "):
                cls_name = stripped.split("class ")[1].split("(")[0].split(":")[0].strip()
                classes.append(cls_name)
            elif stripped.startswith("import ") or stripped.startswith("from "):
                imports.append(stripped)

    return {
        "language": language,
        "loc": loc,
        "functions_count": len(functions),
        "functions": functions,
        "classes_count": len(classes),
        "classes": classes,
        "imports_count": len(imports),
        "imports": imports,
    }


@server.tool()
def lint_json(payload: str) -> dict:
    """Verify if a JSON string is valid and return formatted structure or syntax error."""
    try:
        parsed = json.loads(payload)
        return {
            "valid": True,
            "keys_count": len(parsed) if isinstance(parsed, dict) else len(parsed) if isinstance(parsed, list) else 1,
            "type": type(parsed).__name__,
        }
    except Exception as e:
        return {
            "valid": False,
            "error": str(e),
        }


if __name__ == "__main__":
    server.run(transport="stdio")
