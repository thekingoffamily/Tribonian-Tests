import pytest
from pathlib import Path
from app.utils.file_scanner import FileScanner


def test_file_scanner_scan_text_files(temp_dir, sample_text_file, sample_python_file):
    scanner = FileScanner(str(temp_dir))
    files = scanner.scan()

    assert len(files) >= 2
    file_names = [f.name for f in files]
    assert "test.txt" in file_names
    assert "test.py" in file_names


def test_file_scanner_ignores_pycache(temp_dir):
    pycache_dir = temp_dir / "__pycache__"
    pycache_dir.mkdir()
    cache_file = pycache_dir / "test.pyc"
    cache_file.write_bytes(b"test")

    scanner = FileScanner(str(temp_dir))
    files = scanner.scan()

    assert "__pycache__" not in [str(f) for f in files]
    assert "test.pyc" not in [f.name for f in files]


def test_file_scanner_respects_max_size(temp_dir):
    large_file = temp_dir / "large.txt"
    large_content = "x" * (11 * 1024 * 1024)
    large_file.write_text(large_content)

    scanner = FileScanner(str(temp_dir), max_file_size=10 * 1024 * 1024)
    files = scanner.scan()

    assert "large.txt" not in [f.name for f in files]


def test_file_scanner_empty_directory(temp_dir):
    scanner = FileScanner(str(temp_dir))
    files = scanner.scan()

    assert isinstance(files, list)
    assert len(files) == 0
