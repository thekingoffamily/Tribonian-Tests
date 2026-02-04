from pathlib import Path
from typing import Optional
from app.processors.base import BaseProcessor
from app.providers.vision import VisionProvider
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.processor.image")


class ImageProcessor(BaseProcessor):
    IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}

    def __init__(self, vision_provider: Optional[VisionProvider] = None):
        self.vision = vision_provider
        logger.info("ImageProcessor initialized")

    def can_process(self, file_path: Path) -> bool:
        can = file_path.suffix.lower() in self.IMAGE_EXTENSIONS
        logger.debug(f"ImageProcessor.can_process({file_path.name}): {can}")
        return can

    def process(self, file_path: Path) -> str:
        logger.info(f"Processing image file: {file_path}")
        if not self.vision:
            logger.warning("Vision provider not available")
            return f"Image file: {file_path.name}\nVision provider not available"

        try:
            from PIL import Image

            img = Image.open(file_path)
            width, height = img.size
            format_name = img.format or "Unknown"
            logger.info(f"Image opened: {file_path}, format: {format_name}, size: {width}x{height}")

            prompt = "Извлеки весь текст из этого изображения. Включи любой видимый текст, числа и содержимое. Если это страница книги, документа или содержит печатный текст, полностью и точно переведи его. Если изображение не содержит в основном текст, опиши его содержимое. Отвечай на русском языке."

            logger.info("Sending image to vision provider for analysis")
            ai_text = self.vision.analyze_image(file_path, prompt)
            logger.info(f"Vision analysis completed for {file_path}")

            result = f"Image file: {file_path.name}\n"
            result += f"Format: {format_name}\n"
            result += f"Dimensions: {width}x{height}\n\n"
            result += f"AI extracted content:\n{ai_text}"

            return result
        except ImportError as e:
            logger.error(f"Pillow not installed: {e}")
            return f"Image file: {file_path.name}\nPillow not installed. Install with: pip install Pillow"
        except Exception as e:
            logger.exception(f"Error processing image {file_path}: {e}")
            return f"Error processing image {file_path.name}: {str(e)}"
