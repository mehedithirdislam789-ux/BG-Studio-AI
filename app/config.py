"""Application configuration and storage."""

import json
import os
import sys
from pathlib import Path


DATA_DIR = Path(r"D:\BG_Studio_AI_Data")

CONFIG_DIR = DATA_DIR / "Config"
DATABASE_DIR = DATA_DIR / "Database"
EXPORT_DIR = DATA_DIR / "Exports"
LOG_DIR = DATA_DIR / "Logs"
TEMP_DIR = DATA_DIR / "Temp"
CACHE_DIR = DATA_DIR / "Cache"

SETTINGS_FILE = CONFIG_DIR / "settings.json"
DATABASE_FILE = DATABASE_DIR / "history.db"

API_PROVIDER = "Cutout Labs"
API_BASE_URL = "https://api.cutoutlabs.com/v1.0"

API_REMOVE_URL = f"{API_BASE_URL}/removebg"
API_ACCOUNT_URL = f"{API_BASE_URL}/account"

API_TIMEOUT = (10, 120)
API_REQUEST_INTERVAL = 6.5

MAX_IMAGE_BYTES = 12_000_000
MAX_IMAGE_PIXELS = 12_000_000

SUPPORTED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP",
}

DEFAULT_SETTINGS = {
    "language": "en",
    "theme": "dark",
    "export_directory": str(EXPORT_DIR),
    "export_format": "PNG",
    "export_quality": 95,
    "privacy_accepted": False,
    "sidebar_collapsed": False,
}


def resource_path(relative_path):
    """Return a resource path in development or packaged mode."""

    base = Path(
        getattr(
            sys,
            "_MEIPASS",
            Path(__file__).resolve().parent.parent,
        )
    )

    return base / relative_path


def initialize_storage():
    """Create required application directories."""

    directories = (
        DATA_DIR,
        CONFIG_DIR,
        DATABASE_DIR,
        EXPORT_DIR,
        LOG_DIR,
        TEMP_DIR,
        CACHE_DIR,
    )

    for directory in directories:
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    os.environ["TEMP"] = str(TEMP_DIR)
    os.environ["TMP"] = str(TEMP_DIR)


class Settings:

    def __init__(self):
        self.data = DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        if not SETTINGS_FILE.exists():
            return

        try:
            with SETTINGS_FILE.open(
                "r",
                encoding="utf-8",
            ) as file:

                saved = json.load(file)

            if isinstance(saved, dict):
                self.data.update(saved)

        except (OSError, ValueError):
            pass

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        self.save()

    def save(self):
        temporary = SETTINGS_FILE.with_suffix(".tmp")

        with temporary.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                self.data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        temporary.replace(SETTINGS_FILE)