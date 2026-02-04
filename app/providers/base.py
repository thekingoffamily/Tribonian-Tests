from abc import ABC, abstractmethod


class BaseProvider(ABC):
    @abstractmethod
    def generate_summary(self, content: str) -> str:
        pass
