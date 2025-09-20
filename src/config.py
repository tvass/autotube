"""Configuration loader for Autotube."""

import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

CONFIG = {}


def load_config(config_path: str = "config/config.yaml"):
    """Load configuration into global CONFIG dictionary.

    Environment variables override config file values.
    If config file doesn't exist, uses defaults.

    Args:
        config_path: Path to config file
    """
    global CONFIG

    # Load environment variables from .env file
    load_dotenv()

    # Default values if config file is missing
    yaml_config = {
        "rss_feed_url": "",
        "download": {"output_directory": "./downloads", "max_videos": 10},
    }

    # Try to load config file if it exists
    config_file = Path(config_path)
    if config_file.exists():
        try:
            with open(config_path, "r") as f:
                loaded_config = yaml.safe_load(f)
                if loaded_config:
                    yaml_config.update(loaded_config)
        except Exception as e:
            print(f"Warning: Could not load config file: {e}")
            print("Using default configuration values.")

    CONFIG.clear()
    CONFIG.update(
        {
            "RSS_FEED_URL": os.environ.get(
                "RSS_FEED_URL", yaml_config.get("rss_feed_url", "")
            ),
            "OUTPUT_DIRECTORY": os.environ.get(
                "OUTPUT_DIRECTORY",
                yaml_config.get("download", {}).get("output_directory", "./downloads"),
            ),
            "INTERVAL": int(
                os.environ.get(
                    "INTERVAL", yaml_config.get("download", {}).get("interval", 300)
                )
            ),
            "AUTO_DOWNLOAD": os.environ.get(
                "AUTO_DOWNLOAD",
                str(yaml_config.get("download", {}).get("auto_download", False)),
            ).lower()
            in ("true", "1", "yes", "on"),
            "MAX_VIDEOS": int(
                os.environ.get(
                    "MAX_VIDEOS", yaml_config.get("download", {}).get("max_videos", 10)
                )
            ),
        }
    )
    return CONFIG
