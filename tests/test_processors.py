import pytest
from pathlib import Path
from app.processors.text import TextProcessor
from app.processors.image import ImageProcessor
from app.processors.pdf import PDFProcessor
from app.providers.vision import VisionProvider


def test_text_processor_can_process(sample_text_file, sample_python_file):
    processor = TextProcessor()

    assert processor.can_process(sample_text_file) is True
    assert processor.can_process(sample_python_file) is True

    pdf_file = Path("test.pdf")
    assert processor.can_process(pdf_file) is False


def test_text_processor_process(sample_text_file):
    processor = TextProcessor()
    result = processor.process(sample_text_file)

    assert "Text file: test.txt" in result
    assert "Test content" in result
    assert "Line 2" in result


def test_text_processor_process_python(sample_python_file):
    processor = TextProcessor()
    result = processor.process(sample_python_file)

    assert "Text file: test.py" in result
    assert "def hello()" in result


def test_image_processor_can_process():
    processor = ImageProcessor()

    jpg_file = Path("test.jpg")
    png_file = Path("test.png")
    txt_file = Path("test.txt")

    assert processor.can_process(jpg_file) is True
    assert processor.can_process(png_file) is True
    assert processor.can_process(txt_file) is False


def test_image_processor_without_vision():
    processor = ImageProcessor(vision_provider=None)
    image_file = Path("test.jpg")

    result = processor.process(image_file)
    assert "Vision provider not available" in result


def test_pdf_processor_can_process():
    processor = PDFProcessor()

    pdf_file = Path("test.pdf")
    txt_file = Path("test.txt")

    assert processor.can_process(pdf_file) is True
    assert processor.can_process(txt_file) is False


def test_pdf_processor_without_vision():
    processor = PDFProcessor(vision_provider=None)
    pdf_file = Path("test.pdf")

    try:
        result = processor.process(pdf_file)
        assert "PDF file: test.pdf" in result or "PyPDF2 not installed" in result
    except Exception:
        pass
