import pytest
from pathlib import Path
from app.agents.file_router import FileRouterAgent, FileRouterState
from app.processors.text import TextProcessor
from app.processors.image import ImageProcessor
from app.processors.pdf import PDFProcessor
from app.providers.vision import VisionProvider


def test_file_router_agent_init():
    agent = FileRouterAgent()

    assert len(agent.processors) == 3
    assert isinstance(agent.processors[0], PDFProcessor)
    assert isinstance(agent.processors[1], ImageProcessor)
    assert isinstance(agent.processors[2], TextProcessor)


def test_file_router_agent_init_with_vision():
    vision_provider = VisionProvider(api_key="test")
    agent = FileRouterAgent(vision_provider=vision_provider)

    assert agent.vision_provider == vision_provider
    assert agent.processors[0].vision == vision_provider
    assert agent.processors[1].vision == vision_provider


def test_file_router_agent_detect_file_type():
    agent = FileRouterAgent()

    state: FileRouterState = {
        "file_path": Path("test.pdf"),
        "file_type": "",
        "processed_content": "",
        "processor": None
    }

    result = agent._detect_file_type(state)
    assert result["file_type"] == "pdf"

    state["file_path"] = Path("test.jpg")
    result = agent._detect_file_type(state)
    assert result["file_type"] == "image"

    state["file_path"] = Path("test.txt")
    result = agent._detect_file_type(state)
    assert result["file_type"] == "text"

    state["file_path"] = Path("test.xyz")
    result = agent._detect_file_type(state)
    assert result["file_type"] == "unknown"


def test_file_router_agent_process_text_file(sample_text_file):
    agent = FileRouterAgent()
    result = agent.process_file(sample_text_file)

    assert "Text file: test.txt" in result
    assert "Test content" in result


def test_file_router_agent_process_files(temp_dir, sample_text_file, sample_python_file):
    agent = FileRouterAgent()
    files = [sample_text_file, sample_python_file]
    results = agent.process_files(files, root_path=temp_dir)

    assert len(results) == 2
    assert "test.txt" in results
    assert "test.py" in results
