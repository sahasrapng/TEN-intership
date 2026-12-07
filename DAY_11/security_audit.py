
import ast
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

SECRET_PATTERNS = [
    re.compile(
        r"""(?i)(api_key|secret_key|password|token)\s*=\s*["'][^"']{4,}["']"""
    ),
    re.compile(
        r"""(?i)["'](api_key|secret_key|password|token)["']\s*:\s*["'][^"']{4,}["']"""
    )
]

IGNORED_DIRECTORIES = {
    ".git",
    "__pycache__",
    "results",
    ".pytest_cache"
}

SCANNED_EXTENSIONS = {
    ".py",
    ".json",
    ".yml",
    ".yaml"
}


def find_unsafe_calls(content):
    issues = []

    try:
        tree = ast.parse(content)
    except SyntaxError:
        return ["Could not parse Python file"]

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):

            if isinstance(node.func, ast.Name):
                if node.func.id in {"eval", "exec"}:
                    issues.append(
                        f"{node.func.id}() call on line {node.lineno}"
                    )

            if isinstance(node.func, ast.Attribute):
                if (
                    isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "yaml"
                    and node.func.attr == "load"
                ):
                    issues.append(
                        f"Unsafe yaml.load() on line {node.lineno}"
                    )

            for keyword in node.keywords:
                if (
                    keyword.arg == "shell"
                    and isinstance(keyword.value, ast.Constant)
                    and keyword.value.value is True
                ):
                    issues.append(
                        f"shell=True on line {node.lineno}"
                    )

    return issues


def audit_security():
    issues = []

    for file_path in BASE_DIR.rglob("*"):
        if not file_path.is_file():
            continue

        if any(
            part in IGNORED_DIRECTORIES
            for part in file_path.relative_to(BASE_DIR).parts
        ):
            continue

        if file_path.suffix not in SCANNED_EXTENSIONS:
            continue

        relative_path = file_path.relative_to(BASE_DIR)

        try:
            content = file_path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            issues.append(f"Could not inspect: {relative_path}")
            continue

        for pattern in SECRET_PATTERNS:
            if pattern.search(content):
                issues.append(
                    f"Possible hardcoded secret in {relative_path}"
                )
                break

        if file_path.suffix == ".py":
            for problem in find_unsafe_calls(content):
                issues.append(f"{problem} in {relative_path}")

        permissions = file_path.stat().st_mode

        if permissions & 0o002:
            issues.append(
                f"World-writable file: {relative_path}"
            )

    print("\nSECURITY AUDIT")
    print("=" * 35)

    if issues:
        for issue in issues:
            print(f"WARNING: {issue}")

        print(f"\nTotal issues found: {len(issues)}")
        return False

    print("No issues detected by these checks.")
    return True


if __name__ == "__main__":
    if not audit_security():
        raise SystemExit(1)
