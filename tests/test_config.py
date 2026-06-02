from codie.config import AppConfig, load_config, mask_secret


def test_missing_config_creates_defaults(tmp_path) -> None:
    path = tmp_path / "config.toml"
    config = load_config(path)
    assert isinstance(config, AppConfig)
    assert config.default_provider == "local"
    assert path.exists()


def test_mask_secret_never_returns_raw_key() -> None:
    assert mask_secret("") == "not set"
    assert mask_secret("abc123") == "****"
    assert mask_secret("sk-test-secret") == "sk-t...cret"
