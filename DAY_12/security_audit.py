import ast
import re
from pathlib import Path
SECRET_PATTERN = re.compile(
    r"""(?i)(password|api_key|secret|token)\s*[:=]\s*['"][^'"]+['"]"""
)
UNSAFE_FUNCTIONS = {"eval", "exec"}
def audit_project(project_dir):
    project_dir = Path(project_dir).resolve()
    if not project_dir.is_dir():
        raise ValueError("Project directory does not exist")
    findings = []
    for path in project_dir.rglob("*.py"):
        if any(part in {".git", "__pycache__", ".venv"} for part in path.parts):
            continue
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            findings.append(f"Could not read {path.name}")
            continue
        for line_number, line in enumerate(source.splitlines(), 1):
            if SECRET_PATTERN.search(line):
                findings.append(
                    f"Possible secret: {path.name}:{line_number}"
                )
        try:
            tree = ast.parse(source)
        except SyntaxError:
            findings.append(f"Syntax error: {path.name}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = (
                    node.func.id
                    if isinstance(node.func, ast.Name)
                    else None
                )
                if name in UNSAFE_FUNCTIONS:
                    findings.append(
                        f"Unsafe call {name}: {path.name}:{node.lineno}"
                    )
        try:
            if path.stat().st_mode & 0o002:
                findings.append(f"World-writable file: {path.name}")
        except OSError:
            findings.append(f"Cannot inspect permissions: {path.name}")

    if findings:
        print("Security findings:")
        for finding in findings:
            print("-", finding)
    else:
        print("No issues detected by basic security checks.")

    return findings
