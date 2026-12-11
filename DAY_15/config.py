import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "settings.json"


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError("Settings file not found")

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "significance_level",
        "output_directory",
        "data_directory"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing configuration: {key}")

    if (
        isinstance(settings["record_count"], bool)
        or not isinstance(settings["record_count"], int)
        or settings["record_count"] <= 0
    ):
        raise ValueError("Record count must be a positive integer")

    if (
        isinstance(settings["random_seed"], bool)
        or not isinstance(settings["random_seed"], int)
    ):
        raise ValueError("Random seed must be an integer")

    alpha = settings["significance_level"]
    if not isinstance(alpha, (int, float)) or not 0 < alpha < 1:
        raise ValueError("Significance level must be between 0 and 1")

    for key in ["output_directory", "data_directory"]:
        path = Path(settings[key])
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Unsafe directory setting: {key}")

    return settings
