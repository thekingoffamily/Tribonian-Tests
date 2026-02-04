from typing import TypedDict, List, Dict, Optional
from pathlib import Path
from langgraph.graph import StateGraph, END
from app.processors.base import BaseProcessor
from app.processors.text import TextProcessor
from app.processors.pdf import PDFProcessor
from app.processors.image import ImageProcessor
from app.providers.vision import VisionProvider
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.agent.router")


class FileRouterState(TypedDict):
    file_path: Path
    file_type: str
    processed_content: str
    processor: Optional[BaseProcessor]


class FileRouterAgent:
    def __init__(self, vision_provider: Optional[VisionProvider] = None):
        self.vision_provider = vision_provider
        self.processors: List[BaseProcessor] = [
            PDFProcessor(vision_provider=vision_provider),
            ImageProcessor(vision_provider=vision_provider),
            TextProcessor()
        ]
        self.graph = self._build_graph()
        logger.info("FileRouterAgent initialized with processors")

    def _build_graph(self) -> StateGraph:
        logger.debug("Building LangGraph workflow")
        workflow = StateGraph(FileRouterState)

        workflow.add_node("detect_type", self._detect_file_type)
        workflow.add_node("process_file", self._process_file)

        workflow.set_entry_point("detect_type")
        workflow.add_edge("detect_type", "process_file")
        workflow.add_edge("process_file", END)

        return workflow.compile()

    def _detect_file_type(self, state: FileRouterState) -> FileRouterState:
        file_path = state["file_path"]
        suffix = file_path.suffix.lower()

        if suffix == '.pdf':
            file_type = "pdf"
        elif suffix in {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg'}:
            file_type = "image"
        elif suffix in {'.txt', '.md', '.py', '.js', '.html', '.css', '.json', '.xml', '.yaml', '.yml', '.csv', '.log'}:
            file_type = "text"
        else:
            file_type = "unknown"

        logger.debug(f"Detected file type '{file_type}' for {file_path.name}")
        state["file_type"] = file_type
        return state

    def _process_file(self, state: FileRouterState) -> FileRouterState:
        file_path = state["file_path"]
        logger.debug(f"Processing file: {file_path}")

        for processor in self.processors:
            if processor.can_process(file_path):
                logger.info(f"Using processor {processor.__class__.__name__} for {file_path.name}")
                state["processor"] = processor
                state["processed_content"] = processor.process(file_path)
                logger.info(f"File {file_path.name} processed successfully")
                return state

        logger.warning(f"No processor found for file type: {file_path.suffix}")
        state["processed_content"] = f"Unsupported file type: {file_path.name}"
        return state

    def process_file(self, file_path: Path) -> str:
        logger.info(f"Processing single file: {file_path}")
        initial_state: FileRouterState = {
            "file_path": file_path,
            "file_type": "",
            "processed_content": "",
            "processor": None
        }

        result = self.graph.invoke(initial_state)
        logger.debug(f"File processing completed: {file_path}")
        return result["processed_content"]

    def process_files(self, file_paths: List[Path], root_path: Optional[Path] = None) -> Dict[str, str]:
        logger.info(f"Processing {len(file_paths)} files")
        results = {}
        for idx, file_path in enumerate(file_paths, 1):
            if root_path and file_path.is_relative_to(root_path):
                rel_path = str(file_path.relative_to(root_path))
            else:
                rel_path = file_path.name
            try:
                logger.debug(f"Processing file {idx}/{len(file_paths)}: {file_path}")
                content = self.process_file(file_path)
                results[rel_path] = content
            except Exception as e:
                logger.exception(f"Error processing file {file_path}: {e}")
                results[rel_path] = f"Error processing {file_path.name}: {str(e)}"
        logger.info(f"Processed {len(results)} files successfully")
        return results
