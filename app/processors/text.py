from pathlib import Path
from app.processors.base import BaseProcessor
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.processor.text")


class TextProcessor(BaseProcessor):
    TEXT_EXTENSIONS = {'.txt', '.md', '.py', '.js', '.html', '.css', '.json', '.xml', '.yaml', '.yml', '.csv', '.log'}

    def can_process(self, file_path: Path) -> bool:
        can = file_path.suffix.lower() in self.TEXT_EXTENSIONS
        logger.debug(f"TextProcessor.can_process({file_path.name}): {can}")
        return can

    def process(self, file_path: Path) -> str:
        logger.info(f"Processing text file: {file_path}")
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            logger.info(f"Successfully read text file: {file_path}, size: {len(content)} chars")
            return f"Text file: {file_path.name}\nContent:\n{content}"
        except Exception as e:
            logger.error(f"Error reading text file {file_path}: {e}")
            return f"Error reading text file {file_path.name}: {str(e)}"
