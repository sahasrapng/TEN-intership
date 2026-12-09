import json
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent


def load_settings():
    config_path = BASE_DIR / "config" / "settings.json"

    with open(config_path, "r", encoding="utf-8") as file:
        settings = json.load(file)

    return validate_settings(settings)


def validate_settings(settings):
    required = [
        "input_file",
        "output_file",
        "report_file",
        "max_records",
        "fill_method",
        "random_seed"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

    if not isinstance(settings["max_records"], int):
        raise ValueError("max_records must be an integer.")

    if not 1 <= settings["max_records"] <= 10000:
        raise ValueError("max_records must be between 1 and 10000.")

    if settings["fill_method"] != "ffill_bfill":
        raise ValueError("Unsupported fill method.")

    for key in ["input_file", "output_file", "report_file"]:
        path = Path(settings[key])

        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe file path: {key}")

    return settings
