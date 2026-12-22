"""Typed configuration tests."""

import pytest
from pydantic import ValidationError

from backend.app.core.config import Settings


def test_configuration_uses_safe_defaults_when_env_file_is_missing() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "Rakshak AI"
    assert settings.environment == "development"
    assert settings.debug is False
    assert settings.log_level == "INFO"


def test_environment_variables_override_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RAKSHAK_APP_NAME", "Test Rakshak")
    monkeypatch.setenv("RAKSHAK_ENVIRONMENT", "test")
    monkeypatch.setenv("RAKSHAK_DEBUG", "true")
    monkeypatch.setenv("RAKSHAK_LOG_LEVEL", "DEBUG")

    settings = Settings(_env_file=None)

    assert settings.app_name == "Test Rakshak"
    assert settings.environment == "test"
    assert settings.debug is True
    assert settings.log_level == "DEBUG"


def test_invalid_environment_value_fails_validation() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, environment="invalid")


def test_invalid_log_level_fails_validation() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, log_level="TRACE")
