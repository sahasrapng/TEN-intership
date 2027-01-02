
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DEFAULT_SETTINGS = {
    "record_count": 130000,
    "user_count": 10000,
    "ratings_per_movie": 5,
    "random_seed": 42,
    "batch_size": 5000,
    "query_limit": 100
}


def load_settings(config_path=None):
    path = (
        Path(config_path)
        if config_path is not None
        else BASE_DIR / "config" / "settings.json"
    )

    if not path.is_file():
        raise FileNotFoundError(f"Settings file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        settings = json.load(file)

    if not isinstance(settings, dict):
        raise ValueError("Settings must be a JSON object.")

    required = [
        "record_count",
        "user_count",
        "ratings_per_movie",
        "random_seed",
        "batch_size",
        "query_limit"
    ]

    for key in required:
        if key not in settings:
            raise ValueError(f"Missing setting: {key}")

    for key in [
        "record_count",
        "user_count",
        "ratings_per_movie",
        "batch_size",
        "query_limit"
    ]:
        value = settings[key]

        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{key} must be an integer.")

        if value <= 0:
            raise ValueError(f"{key} must be positive.")

    if (
        isinstance(settings["random_seed"], bool)
        or not isinstance(settings["random_seed"], int)
    ):
        raise ValueError("random_seed must be an integer.")

    return settings
