import os
from pathlib import Path
from typing import List
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.scanner")


class FileScanner:
    def __init__(self, root_path: str, max_file_size: int = 10 * 1024 * 1024):
        self.root_path = Path(root_path)
        self.max_file_size = max_file_size
        self.ignore_patterns = {'.git', '__pycache__', '.pytest_cache', 'node_modules', '.venv', 'venv'}
        logger.info(f"FileScanner initialized for path: {root_path}, max_size: {max_file_size}")

    def scan(self) -> List[Path]:
        logger.info(f"Starting scan of directory: {self.root_path}")
        files = []
        for file_path in self._walk_files():
            if self._should_include(file_path):
                files.append(file_path)
        logger.info(f"Scan completed. Found {len(files)} files")
        return files

    def _walk_files(self) -> List[Path]:
        files = []
        for root, dirs, filenames in os.walk(self.root_path):
            dirs[:] = [d for d in dirs if d not in self.ignore_patterns]
            for filename in filenames:
                file_path = Path(root) / filename
                files.append(file_path)
        return files

    def _should_include(self, file_path: Path) -> bool:
        if file_path.is_symlink():
            logger.debug(f"Skipping symlink: {file_path}")
            return False
        if any(part in self.ignore_patterns for part in file_path.parts):
            logger.debug(f"Skipping ignored path: {file_path}")
            return False
        try:
            file_size = file_path.stat().st_size
            if file_size > self.max_file_size:
                logger.debug(f"Skipping large file: {file_path} ({file_size} bytes)")
                return False
        except Exception as e:
            logger.warning(f"Error checking file {file_path}: {e}")
            return False
        return True
