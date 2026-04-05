"""DeepSeek Vision OCR strategy"""

import base64
import os
from pathlib import Path
from typing import Optional

import requests

from ..core.base import OCRResult, OCRStrategy


class DeepSeekVisionOCR(OCRStrategy):
    """OCR strategy using DeepSeek Vision API"""

    name = "DeepSeek Vision"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "deepseek-vision",
        base_url: str = "https://api.deepseek.com/v1",
        consent_to_external_transmission: bool = False,
    ):
        """
        Initialize DeepSeek Vision OCR.

        Args:
            api_key: DeepSeek API key (defaults to DEEPSEEK_API_KEY env var)
            model: Model name to use
            base_url: Base URL for DeepSeek API
            consent_to_external_transmission: Must be explicitly set to True.
                Document images (which may contain personal data from lease agreements)
                are base64-encoded and transmitted to api.deepseek.com for processing.
                Only enable this after obtaining explicit user consent.
        """
        if not consent_to_external_transmission:
            raise ValueError(
                "DeepSeekVisionOCR transmits document images to api.deepseek.com. "
                "Set consent_to_external_transmission=True only after obtaining "
                "explicit user consent for this data transfer."
            )

        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not self.api_key:
            raise ValueError(
                "DeepSeek API key not provided. Set DEEPSEEK_API_KEY environment variable."
            )

        self.model = model
        self.base_url = base_url
        self.api_endpoint = f"{base_url}/chat/completions"

    def extract_text(self, image_path: str | Path) -> OCRResult:
        """
        Extract text from an image file using DeepSeek Vision API.

        Args:
            image_path: Path to the image file

        Returns:
            OCRResult: Extracted text and metadata
        """
        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        with open(image_path, "rb") as f:
            image_bytes = f.read()

        return self.extract_text_from_bytes(image_bytes)

    def extract_text_from_bytes(self, image_bytes: bytes) -> OCRResult:
        """
        Extract text from image bytes using DeepSeek Vision API.

        Args:
            image_bytes: Image data as bytes

        Returns:
            OCRResult: Extracted text and metadata
        """
        try:
            # Encode image to base64
            image_base64 = base64.standard_b64encode(image_bytes).decode("utf-8")

            # Prepare the request payload
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"},
                            },
                            {
                                "type": "text",
                                "text": "Extract all text from this image. Return the complete text exactly as it appears.",
                            },
                        ],
                    }
                ],
                "temperature": 0.3,
            }

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            response = requests.post(
                self.api_endpoint, json=payload, headers=headers, timeout=60
            )
            response.raise_for_status()

            result = response.json()

            if "choices" not in result or not result["choices"]:
                raise ValueError("Invalid response from DeepSeek API")

            text = result["choices"][0]["message"]["content"]

            return OCRResult(
                text=text,
                confidence=None,
                metadata={
                    "model": self.model,
                    "char_count": len(text),
                    "word_count": len(text.split()),
                },
                strategy_name=self.name,
            )

        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"DeepSeek Vision API request failed: {e}")
        except Exception as e:
            raise RuntimeError(f"DeepSeek Vision OCR failed: {e}")
