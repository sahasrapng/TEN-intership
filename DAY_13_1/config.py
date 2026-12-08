import json
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).parent


def load_settings():
    config_path = BASE_DIR / "config" / "settings.json"

    with open(config_path, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_settings(settings):
    urls = settings.get("target_urls", [])

    if not isinstance(urls, list):
        raise ValueError("target_urls must be a list.")

    for url in urls:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(f"Invalid public URL: {url}")

        if parsed.username or parsed.password:
            raise ValueError("URLs containing credentials are not allowed.")

    if not isinstance(settings.get("max_records"), int):
        raise ValueError("max_records must be an integer.")

    if settings["max_records"] <= 0:
        raise ValueError("max_records must be positive.")

    if settings["timeout"] <= 0:
        raise ValueError("Timeout must be positive.")

    if settings["request_delay"] < 0:
        raise ValueError("Request delay cannot be negative.")

    return settings
