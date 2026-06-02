from __future__ import annotations

import os
import tomllib
from pathlib import Path

import tomli_w
from pydantic import BaseModel, Field

from codie.constants import DEFAULT_MODEL, DEFAULT_PROVIDER
from codie.paths import config_file, ensure_dirs


class ProviderConfig(BaseModel):
    provider: str = DEFAULT_PROVIDER
    model: str = DEFAULT_MODEL
    key_storage: str = "environment"


class AppConfig(BaseModel):
    default_provider: str = DEFAULT_PROVIDER
    providers: dict[str, ProviderConfig] = Field(
        default_factory=lambda: {
            "local": ProviderConfig(),
            "openai": ProviderConfig(provider="openai", model="gpt-4o-mini"),
            "anthropic": ProviderConfig(provider="anthropic", model="claude-3-5-haiku-latest"),
            "gemini": ProviderConfig(provider="gemini", model="gemini-1.5-flash"),
            "openrouter": ProviderConfig(provider="openrouter", model="openai/gpt-4o-mini"),
        }
    )
    compact_mode: bool = False
    demo_mode: bool = True

    def masked_keys(self) -> dict[str, str]:
        keys = {
            "openai": os.getenv("CODIE_OPENAI_API_KEY", ""),
            "anthropic": os.getenv("CODIE_ANTHROPIC_API_KEY", ""),
            "gemini": os.getenv("CODIE_GEMINI_API_KEY", ""),
            "openrouter": os.getenv("CODIE_OPENROUTER_API_KEY", ""),
        }
        return {name: mask_secret(value) for name, value in keys.items()}


def mask_secret(value: str | None) -> str:
    if not value:
        return "not set"
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}...{value[-4:]}"


def load_config(path: Path | None = None) -> AppConfig:
    cfg_path = path or config_file()
    if path is None:
        ensure_dirs()
    else:
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
    if not cfg_path.exists():
        cfg = AppConfig()
        save_config(cfg, cfg_path)
        return cfg
    with cfg_path.open("rb") as handle:
        data = tomllib.load(handle)
    return AppConfig.model_validate(data)


def save_config(config: AppConfig, path: Path | None = None) -> None:
    cfg_path = path or config_file()
    if path is None:
        ensure_dirs()
    else:
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg_path.write_text(tomli_w.dumps(config.model_dump()), encoding="utf-8")
