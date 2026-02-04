from abc import ABC, abstractmethod
from pathlib import Path


class BaseProcessor(ABC):
    @abstractmethod
    def can_process(self, file_path: Path) -> bool:
        pass

    @abstractmethod
    def process(self, file_path: Path) -> str:
        pass
