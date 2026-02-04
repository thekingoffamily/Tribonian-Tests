import pytest
import tempfile
import os
from pathlib import Path


@pytest.fixture
def temp_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_text_file(temp_dir):
    file_path = temp_dir / "test.txt"
    file_path.write_text("Test content\nLine 2", encoding='utf-8')
    return file_path


@pytest.fixture
def sample_python_file(temp_dir):
    file_path = temp_dir / "test.py"
    file_path.write_text("def hello():\n    return 'world'", encoding='utf-8')
    return file_path


@pytest.fixture
def sample_markdown_file(temp_dir):
    file_path = temp_dir / "test.md"
    file_path.write_text("# Title\n\nSome content", encoding='utf-8')
    return file_path
