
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

UNSAFE_PATTERNS = {
    "eval() usage": re.compile(r"\beval\s*\("),
    "exec() usage": re.compile(r"\bexec\s*\("),
    "shell=True usage": re.compile(r"\bshell\s*=\s*True"),
    "unsafe YAML loading": re.compile(r"\byaml\.load\s*\(")
}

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


def audit_security():
    issues = []

    for file_path in BASE_DIR.rglob("*"):
        if not file_path.is_file():
            continue

        if any(part in IGNORED_DIRECTORIES for part in file_path.parts):
            continue

        if file_path.suffix not in SCANNED_EXTENSIONS:
            continue

        relative_path = file_path.relative_to(BASE_DIR)

        try:
            content = file_path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            issues.append(f"Could not safely inspect: {relative_path}")
            continue

        for pattern in SECRET_PATTERNS:
            if pattern.search(content):
                issues.append(
                    f"Possible hardcoded secret in {relative_path}"
                )
                break

        for name, pattern in UNSAFE_PATTERNS.items():
            if pattern.search(content):
                issues.append(
                    f"{name} found in {relative_path}"
                )

        # Check whether other users can write to this file.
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
    success = audit_security()

    if not success:
        raise SystemExit(1)
