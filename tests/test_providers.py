import pytest
import os
from unittest.mock import Mock, patch
from app.providers.base import BaseProvider
from app.providers.openrouter import OpenRouterProvider
from app.providers.vision import VisionProvider


def test_base_provider_is_abstract():
    with pytest.raises(TypeError):
        BaseProvider()


def test_openrouter_provider_init():
    provider = OpenRouterProvider(api_key="test_key", model="test/model")

    assert provider.api_key == "test_key"
    assert provider.model == "test/model"
    assert provider.base_url == "https://openrouter.ai/api/v1/chat/completions"


def test_openrouter_provider_init_from_env(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "env_key")
    provider = OpenRouterProvider()

    assert provider.api_key == "env_key"


@patch('app.providers.openrouter.requests.post')
def test_openrouter_provider_generate_summary(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Test summary"}}]
    }
    mock_response.raise_for_status = Mock()
    mock_post.return_value = mock_response

    provider = OpenRouterProvider(api_key="test_key")
    result = provider.generate_summary("Test content")

    assert result == "Test summary"
    mock_post.assert_called_once()


def test_vision_provider_init():
    provider = VisionProvider(api_key="test_key", model="test/model")

    assert provider.api_key == "test_key"
    assert provider.model == "test/model"


def test_vision_provider_init_from_env(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "env_key")
    provider = VisionProvider()

    assert provider.api_key == "env_key"
