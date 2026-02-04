from pathlib import Path
from typing import Optional
from app.processors.base import BaseProcessor
from app.providers.vision import VisionProvider
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.processor.pdf")


class PDFProcessor(BaseProcessor):
    def __init__(self, vision_provider: Optional[VisionProvider] = None):
        self.vision = vision_provider
        logger.info("PDFProcessor initialized")

    def can_process(self, file_path: Path) -> bool:
        can = file_path.suffix.lower() == '.pdf'
        logger.debug(f"PDFProcessor.can_process({file_path.name}): {can}")
        return can

    def _extract_text_layer(self, pdf_reader, total_pages: int) -> list:
        logger.info(f"Extracting text layer from {total_pages} pages")
        text_parts = []
        for page_num in range(total_pages):
            page = pdf_reader.pages[page_num]
            text = page.extract_text()
            if text.strip():
                text_parts.append(f"Page {page_num + 1} (text layer):\n{text}")
        logger.info(f"Extracted text from {len(text_parts)} pages")
        return text_parts

    def _extract_ai_from_scans(self, file_path: Path, total_pages: int) -> list:
        if not self.vision:
            logger.warning("Vision provider not available for PDF scan extraction")
            return []

        logger.info(f"Extracting AI text from {total_pages} PDF pages")
        ai_parts = []
        for page_num in range(total_pages):
            try:
                from pdf2image import convert_from_path
                logger.debug(f"Converting PDF page {page_num + 1} to image")
                images = convert_from_path(str(file_path), first_page=page_num + 1, last_page=page_num + 1)
                if images:
                    prompt = f"Извлеки весь текст со страницы {page_num + 1} этого PDF. Если это страница книги, документа или содержит печатный текст, полностью и точно переведи его. Включи весь видимый текст, числа и содержимое. Отвечай на русском языке."
                    logger.debug(f"Sending page {page_num + 1} to vision provider")
                    ai_text = self.vision.analyze_image_pil(images[0], prompt)
                    if ai_text and ai_text.strip():
                        ai_parts.append(f"Page {page_num + 1} (AI from scan):\n{ai_text}")
                        logger.info(f"Successfully extracted AI text from page {page_num + 1}")
            except ImportError:
                logger.warning("pdf2image not installed, skipping AI extraction")
                break
            except Exception as e:
                logger.warning(f"Error processing page {page_num + 1}: {e}")
                continue
        logger.info(f"Extracted AI text from {len(ai_parts)} pages")
        return ai_parts

    def _build_result(self, file_path: Path, text_parts: list, ai_parts: list) -> str:
        result = f"PDF file: {file_path.name}\n"
        if text_parts:
            result += "\n".join(text_parts)
        if ai_parts:
            if text_parts:
                result += "\n\n"
            result += "\n".join(ai_parts)
        if not text_parts and not ai_parts:
            result += "No text extracted from PDF"
        return result

    def process(self, file_path: Path) -> str:
        logger.info(f"Processing PDF file: {file_path}")
        try:
            import PyPDF2
            import io

            with open(file_path, 'rb') as f:
                pdf_data = f.read()

            pdf_stream = io.BytesIO(pdf_data)
            pdf_reader = PyPDF2.PdfReader(pdf_stream)
            total_pages = len(pdf_reader.pages)
            logger.info(f"PDF opened: {file_path}, pages: {total_pages}")

            text_parts = self._extract_text_layer(pdf_reader, total_pages)
            ai_parts = self._extract_ai_from_scans(file_path, total_pages)

            result = self._build_result(file_path, text_parts, ai_parts)
            logger.info(f"PDF processing completed: {file_path}")
            return result
        except ImportError as e:
            logger.error(f"PyPDF2 not installed: {e}")
            return f"PDF file: {file_path.name}\nPyPDF2 not installed. Install with: pip install PyPDF2"
        except Exception as e:
            logger.exception(f"Error processing PDF {file_path}: {e}")
            return f"Error processing PDF {file_path.name}: {str(e)}"
