import requests
from app.providers.base import BaseProvider


class LocalProvider(BaseProvider):
    def __init__(self, base_url: str = "http://localhost:11434/api/generate", model: str = "llama2"):
        self.base_url = base_url
        self.model = model

    def generate_summary(self, content: str) -> str:
        payload = {
            "model": self.model,
            "prompt": f"Create a brief summary of the following content:\n\n{content}",
            "stream": False
        }

        try:
            response = requests.post(self.base_url, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "No response generated").strip()
        except Exception as e:
            return f"Error generating summary: {str(e)}"
