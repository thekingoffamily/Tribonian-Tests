import os
from app.providers.base import BaseProvider
from app.utils.logger import setup_logger

logger = setup_logger("tribonian.provider.g4f")


class G4FProvider(BaseProvider):
    def __init__(self, model: str = None):
        self.model = model or os.getenv("G4F_MODEL", "gpt-4o-mini")
        logger.info(f"G4FProvider initialized with model: {self.model}")

    def generate_summary(self, content: str) -> str:
        logger.info(f"Generating summary with G4F, content length: {len(content)} chars")
        try:
            from g4f.client import Client

            client = Client()
            logger.debug(f"Sending request to G4F with model: {self.model}")
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты помощник, который создает краткие саммари содержимого файлов и кода. Всегда отвечай на русском языке."
                    },
                    {
                        "role": "user",
                        "content": f"Создай краткое саммари следующего содержимого на русском языке:\n\n{content}"
                    }
                ],
                web_search=False
            )

            if not response.choices or not response.choices[0].message:
                logger.error("Empty response from G4F")
                return "Error: Empty response from G4F"

            result = response.choices[0].message.content.strip()
            logger.info(f"Summary generated successfully, length: {len(result)} chars")
            return result
        except ImportError as e:
            logger.error(f"g4f library not installed: {e}")
            return "Error: g4f library not installed. Install with: pip install g4f[all]"
        except Exception as e:
            logger.exception(f"Error generating summary with G4F: {e}")
            return f"Error generating summary: {str(e)}"


class G4FVisionProvider:
    def __init__(self, model: str = None):
        self.model = model or os.getenv("G4F_VISION_MODEL", "gpt-4o-mini")
        logger.info(f"G4FVisionProvider initialized with model: {self.model}")

    def analyze_image(self, image_path, prompt: str = "Extract all text from this image. Include any visible text, numbers, and content. If this is a book page or document, transcribe it completely.") -> str:
        logger.info(f"Analyzing image with G4F: {image_path}")
        try:
            from g4f.client import Client
            from PIL import Image
            import base64
            import io

            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')

            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=95)
            img_bytes = buffer.getvalue()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            logger.debug(f"Image encoded to base64, size: {len(img_base64)} chars")

            client = Client()
            logger.debug("Sending image analysis request to G4F")
            response = client.chat.completions.create(
                model=self.model,
                messages=[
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
                ],
                web_search=False
            )

            if not response.choices or not response.choices[0].message:
                logger.error("Empty response from G4F vision")
                return "Error: Empty response from G4F"

            result = response.choices[0].message.content.strip()
            logger.info(f"Image analysis completed, result length: {len(result)} chars")
            return result
        except ImportError as e:
            logger.error(f"g4f library not installed: {e}")
            return "Error: g4f library not installed. Install with: pip install g4f[all]"
        except Exception as e:
            logger.exception(f"Error analyzing image with G4F: {e}")
            return f"Error analyzing image: {str(e)}"

    def analyze_image_pil(self, img, prompt: str = "Извлеки весь текст из этого изображения. Включи любой видимый текст, числа и содержимое. Если это страница книги или документа, полностью переведи текст. Отвечай на русском языке.") -> str:
        logger.info("Analyzing PIL image with G4F")
        try:
            from g4f.client import Client
            import base64
            import io

            if img.mode != 'RGB':
                img = img.convert('RGB')

            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=95)
            img_bytes = buffer.getvalue()
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            logger.debug(f"PIL image encoded to base64, size: {len(img_base64)} chars")

            client = Client()
            logger.debug("Sending PIL image analysis request to G4F")
            response = client.chat.completions.create(
                model=self.model,
                messages=[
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
                ],
                web_search=False
            )

            if not response.choices or not response.choices[0].message:
                logger.error("Empty response from G4F vision")
                return "Error: Empty response from G4F"

            result = response.choices[0].message.content.strip()
            logger.info(f"PIL image analysis completed, result length: {len(result)} chars")
            return result
        except ImportError as e:
            logger.error(f"g4f library not installed: {e}")
            return "Error: g4f library not installed. Install with: pip install g4f[all]"
        except Exception as e:
            logger.exception(f"Error analyzing PIL image with G4F: {e}")
            return f"Error analyzing image: {str(e)}"
