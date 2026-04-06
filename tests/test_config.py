import pytest
import os
from bot.config import load_settings

def test_validate_config_success(monkeypatch):
    monkeypatch.setenv("TELEGRAM_TOKEN", "123:ABC")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-123")
    
    # Should not raise any Exceptions or exit
    settings = load_settings()
    assert settings.telegram_token == "123:ABC"
    assert settings.openrouter_api_key == "sk-or-123"

def test_validate_config_missing_telegram_token(monkeypatch):
    monkeypatch.delenv("TELEGRAM_TOKEN", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-123")
    
    with pytest.raises(SystemExit):
        load_settings()

def test_validate_config_missing_openrouter_key(monkeypatch):
    monkeypatch.setenv("TELEGRAM_TOKEN", "123:ABC")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    
    with pytest.raises(SystemExit):
        load_settings()
