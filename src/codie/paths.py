from __future__ import annotations

import os
from pathlib import Path


def config_dir() -> Path:
    return Path(os.environ.get("CODIE_CONFIG_DIR", Path.home() / ".config" / "codie"))


def data_dir() -> Path:
    return Path(os.environ.get("CODIE_DATA_DIR", Path.home() / ".local" / "share" / "codie"))


def config_file() -> Path:
    return config_dir() / "config.toml"


def db_file() -> Path:
    return data_dir() / "codie.db"


def ensure_dirs() -> None:
    config_dir().mkdir(parents=True, exist_ok=True)
    data_dir().mkdir(parents=True, exist_ok=True)
