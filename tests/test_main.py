import pytest
import sys
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from main import load_provider, generate_folder_summary


def test_load_provider_openrouter():
    provider = load_provider("openrouter", api_key="test_key")

    assert provider is not None
    assert provider.api_key == "test_key"


def test_load_provider_not_found():
    with pytest.raises(ValueError, match="Provider nonexistent not found"):
        load_provider("nonexistent")


@patch('main.VisionProvider')
@patch('main.FileRouterAgent')
@patch('main.FileScanner')
def test_generate_folder_summary_no_files(mock_scanner, mock_router, mock_vision):
    mock_scanner_instance = Mock()
    mock_scanner_instance.scan.return_value = []
    mock_scanner.return_value = mock_scanner_instance

    provider = Mock()
    provider.generate_summary = Mock(return_value="Summary")

    result = generate_folder_summary("/test/path", provider)

    assert result == "No files found to summarize."


@patch('main.VisionProvider')
@patch('main.FileRouterAgent')
@patch('main.FileScanner')
def test_generate_folder_summary_with_files(mock_scanner, mock_router, mock_vision):
    mock_scanner_instance = Mock()
    mock_scanner_instance.scan.return_value = [Path("test.txt"), Path("test.py")]
    mock_scanner.return_value = mock_scanner_instance

    mock_router_instance = Mock()
    mock_router_instance.process_files.return_value = {
        "test.txt": "Content 1",
        "test.py": "Content 2"
    }
    mock_router.return_value = mock_router_instance

    provider = Mock()
    provider.generate_summary = Mock(return_value="Final summary")

    result = generate_folder_summary("/test/path", provider, api_key="test_key")

    assert result == "Final summary"
    provider.generate_summary.assert_called_once()
