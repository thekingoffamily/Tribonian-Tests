import os
import requests
from typing import Optional
from app.providers.base import BaseProvider
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.provider.openrouter")


class OpenRouterProvider(BaseProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.model = model or os.getenv("OPENROUTER_MODEL", "google/gemma-3-12b-it:free")
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        logger.info(f"OpenRouterProvider initialized with model: {self.model}")

    def generate_summary(self, content: str) -> str:
        logger.info(f"Generating summary with OpenRouter, content length: {len(content)} chars")
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/thekingoffamily/Tribonian-Tests",
            "X-Title": "Tribonian Tests"
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Ты помощник, который создает краткие саммари содержимого файлов и кода. Всегда отвечай на русском языке."
                },
                {
                    "role": "user",
                    "content": f"Создай краткое саммари следующего содержимого на русском языке:\n\n{content}"
                }
            ]
        }

        try:
            if not self.api_key:
                logger.error("OPENROUTER_API_KEY is not set")
                return "Error: OPENROUTER_API_KEY is not set. Please set it in .env file or environment variable."

            logger.debug(f"Sending request to OpenRouter API: {self.base_url}")
            response = requests.post(self.base_url, json=payload, headers=headers, timeout=30)

            if response.status_code == 401:
                logger.error(f"Unauthorized (401) response from OpenRouter: {response.text}")
                return f"Error: Unauthorized (401). Check your OPENROUTER_API_KEY. Response: {response.text}"

            response.raise_for_status()
            result = response.json()

            if "choices" not in result or not result["choices"]:
                logger.error(f"Unexpected response format: {result}")
                return f"Error: Unexpected response format. Response: {result}"

            summary = result["choices"][0]["message"]["content"].strip()
            logger.info(f"Summary generated successfully, length: {len(summary)} chars")
            return summary
        except requests.exceptions.RequestException as e:
            logger.exception(f"Request error generating summary: {e}")
            return f"Error generating summary: {str(e)}"
        except Exception as e:
            logger.exception(f"Error generating summary: {e}")
            return f"Error generating summary: {str(e)}"
