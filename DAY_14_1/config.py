import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_settings():
    path = BASE_DIR / "config" / "settings.json"

    with open(path, "r", encoding="utf-8") as file:
        settings = json.load(file)

    return validate_settings(settings)


def validate_settings(settings):
    required = [
        "database_file",
        "report_file",
        "record_count",
        "batch_size",
        "random_seed"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

    if not isinstance(settings["record_count"], int):
        raise ValueError("record_count must be an integer.")

    if not 1 <= settings["record_count"] <= 2_000_000:
        raise ValueError("record_count must be between 1 and 2,000,000.")

    if not isinstance(settings["batch_size"], int):
        raise ValueError("batch_size must be an integer.")

    if settings["batch_size"] <= 0:
        raise ValueError("batch_size must be positive.")

    for key in ["database_file", "report_file"]:
        path = Path(settings[key])

        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe path in {key}.")

    return settings
