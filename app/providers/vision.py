import os
import base64
import requests
from typing import Optional
from pathlib import Path
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.provider.vision")


class VisionProvider:
    def __init__(self, provider_type: str = None, api_key: Optional[str] = None, model: str = None):
        self.provider_type = provider_type or os.getenv("VISION_PROVIDER", "g4f")
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.model = model or os.getenv("OPENROUTER_VISION_MODEL", "google/gemma-3-12b-it:free")
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self._g4f_provider = None

        logger.info(f"VisionProvider initialized with provider_type: {self.provider_type}")

        if self.provider_type == "g4f":
            try:
                from app.providers.g4f_provider import G4FVisionProvider
                self._g4f_provider = G4FVisionProvider(model=os.getenv("G4F_VISION_MODEL"))
                logger.info("G4F vision provider loaded successfully")
            except ImportError as e:
                logger.warning(f"Failed to load G4F vision provider: {e}")

    def analyze_image(self, image_path: Path, prompt: str = "Извлеки весь текст из этого изображения. Включи любой видимый текст, числа и содержимое. Если это страница книги или документа, полностью переведи текст. Отвечай на русском языке.") -> str:
        try:
            from PIL import Image
            import io

            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')

            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=95)
            img_bytes = buffer.getvalue()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')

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
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ]
            }

            if not self.api_key:
                return "Error: OPENROUTER_API_KEY is not set. Please set it in .env file or environment variable."

            response = requests.post(self.base_url, json=payload, headers=headers, timeout=60)

            if response.status_code == 401:
                return f"Error: Unauthorized (401). Check your OPENROUTER_API_KEY. Response: {response.text}"

            response.raise_for_status()
            result = response.json()

            if "choices" not in result or not result["choices"]:
                return f"Error: Unexpected response format. Response: {result}"

            return result["choices"][0]["message"]["content"].strip()
        except requests.exceptions.RequestException as e:
            return f"Error analyzing image: {str(e)}"
        except Exception as e:
            return f"Error analyzing image: {str(e)}"

    def analyze_image_pil(self, img, prompt: str = "Извлеки весь текст из этого изображения. Включи любой видимый текст, числа и содержимое. Если это страница книги или документа, полностью переведи текст. Отвечай на русском языке.") -> str:
        logger.info(f"Analyzing PIL image with provider: {self.provider_type}")
        if self.provider_type == "g4f" and self._g4f_provider:
            logger.debug("Using G4F vision provider for PIL image")
            return self._g4f_provider.analyze_image_pil(img, prompt)
        logger.debug("Using OpenRouter vision provider for PIL image")
        return self._analyze_image_pil_openrouter(img, prompt)

    def _prepare_image_base64(self, img) -> str:
        import base64
        import io

        if img.mode != 'RGB':
            img = img.convert('RGB')

        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=95)
        img_bytes = buffer.getvalue()
        img_base64 = base64.b64encode(img_bytes).decode('utf-8')
        logger.debug(f"PIL image encoded to base64, size: {len(img_base64)} chars")
        return img_base64

    def _create_vision_payload(self, img_base64: str, prompt: str) -> dict:
        return {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{img_base64}"
                            }
                        }
                    ]
                }
            ]
        }

    def _process_vision_response(self, response) -> str:
        if response.status_code == 401:
            logger.error(f"Unauthorized (401) response from OpenRouter: {response.text}")
            return f"Error: Unauthorized (401). Check your OPENROUTER_API_KEY. Response: {response.text}"

        response.raise_for_status()
        result = response.json()

        if "choices" not in result or not result["choices"]:
            logger.error(f"Unexpected response format: {result}")
            return f"Error: Unexpected response format. Response: {result}"

        analysis_result = result["choices"][0]["message"]["content"].strip()
        logger.info(f"PIL image analysis completed, result length: {len(analysis_result)} chars")
        return analysis_result

    def _get_openrouter_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/thekingoffamily/Tribonian-Tests",
            "X-Title": "Tribonian Tests"
        }

    def _send_vision_request(self, payload: dict) -> requests.Response:
        headers = self._get_openrouter_headers()
        logger.debug(f"Sending vision request to OpenRouter: {self.base_url}")
        return requests.post(self.base_url, json=payload, headers=headers, timeout=60)

    def _handle_vision_error(self, e: Exception) -> str:
        logger.exception(f"Error analyzing PIL image: {e}")
        return f"Error analyzing image: {str(e)}"

    def _analyze_image_pil_openrouter(self, img, prompt: str) -> str:
        if not self.api_key:
            logger.error("OPENROUTER_API_KEY is not set")
            return "Error: OPENROUTER_API_KEY is not set. Please set it in .env file or environment variable."

        try:
            img_base64 = self._prepare_image_base64(img)
            payload = self._create_vision_payload(img_base64, prompt)
            response = self._send_vision_request(payload)
            return self._process_vision_response(response)
        except requests.exceptions.RequestException as e:
            return self._handle_vision_error(e)
        except Exception as e:
            return self._handle_vision_error(e)
        try:
            import io

            if img.mode != 'RGB':
                img = img.convert('RGB')

            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=95)
            img_bytes = buffer.getvalue()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')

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
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ]
            }

            if not self.api_key:
                return "Error: OPENROUTER_API_KEY is not set. Please set it in .env file or environment variable."

            response = requests.post(self.base_url, json=payload, headers=headers, timeout=60)

            if response.status_code == 401:
                return f"Error: Unauthorized (401). Check your OPENROUTER_API_KEY. Response: {response.text}"

            response.raise_for_status()
            result = response.json()

            if "choices" not in result or not result["choices"]:
                return f"Error: Unexpected response format. Response: {result}"

            return result["choices"][0]["message"]["content"].strip()
        except requests.exceptions.RequestException as e:
            return f"Error analyzing image: {str(e)}"
        except Exception as e:
            return f"Error analyzing image: {str(e)}"
