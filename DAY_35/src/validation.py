import json
from pathlib import Path


def load_config(path="config.json"):
    config_path = Path(path)

    if not config_path.is_file():
        raise FileNotFoundError(f"Configuration not found: {path}")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    required = [
        "record_count",
        "random_seed",
        "output_file",
        "performance_file",
        "analysis_report",
        "plots_directory",
        "significance_level",
        "scatter_columns",
        "boxplot_columns",
        "anova_group_column",
        "anova_target_column"
    ]

    for key in required:
        if key not in config:
            raise ValueError(f"Missing configuration: {key}")

    if not isinstance(config["record_count"], int):
        raise ValueError("record_count must be an integer")

    if config["record_count"] <= 0:
        raise ValueError("record_count must be positive")

    if not 0 < config["significance_level"] < 1:
        raise ValueError("Invalid significance level")

    return config
