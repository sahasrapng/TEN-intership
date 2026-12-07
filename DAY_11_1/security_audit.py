import ast
import re
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
SECRET_PATTERN = re.compile(
    r"""(?i)(password|api_key|secret|token)\s*[:=]\s*['"][^'"]+['"]"""
)

UNSAFE_FUNCTIONS = {"eval", "exec"}


def audit_project(project_dir=BASE_DIR):
    project_dir = Path(project_dir).resolve()

    if not project_dir.is_dir():
        raise ValueError("Project directory does not exist")

    findings = []

    for file_path in project_dir.rglob("*.py"):
        if any(part in {".git", "__pycache__", ".venv"} 
               for part in file_path.parts):
            continue

        try:
            source = file_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            findings.append(f"Could not read {file_path.name}")
            continue

        # Detect possible hardcoded secrets.
        for line_number, line in enumerate(source.splitlines(), start=1):
            if SECRET_PATTERN.search(line):
                findings.append(
                    f"Possible hardcoded secret: {file_path.name}:{line_number}"
                )

        # Parse Python and inspect actual function calls.
        try:
            tree = ast.parse(source)
        except SyntaxError:
            findings.append(f"Syntax error: {file_path.name}")
            continue

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                function_name = None

                if isinstance(node.func, ast.Name):
                    function_name = node.func.id

                if function_name in UNSAFE_FUNCTIONS:
                    findings.append(
                        f"Unsafe function {function_name}(): "
                        f"{file_path.name}:{node.lineno}"
                    )

        # Check for world-writable permissions.
        try:
            if file_path.stat().st_mode & 0o002:
                findings.append(
                    f"World-writable file: {file_path.name}"
                )
        except OSError:
            findings.append(f"Could not inspect permissions: {file_path.name}")

    if findings:
        print("Security findings:")
        for finding in findings:
            print("-", finding)
    else:
        print("No issues detected by these basic security checks.")

    return findings


if __name__ == "__main__":
    audit_project()
