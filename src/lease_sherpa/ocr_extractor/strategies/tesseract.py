"""Tesseract OCR strategy"""

import os
from pathlib import Path
from typing import Optional

import pytesseract
from PIL import Image

from ..core.base import OCRResult, OCRStrategy


class TesseractOCR(OCRStrategy):
    """OCR strategy using Tesseract"""

    name = "Tesseract"

    def __init__(self, lang: str = "eng", config: Optional[str] = None):
        """
        Initialize Tesseract OCR.

        Args:
            lang: Language for OCR (default: "eng" for English)
            config: Tesseract config string (optional)
        """
        # Try to find tesseract executable
        tesseract_path = self._find_tesseract()
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self.lang = lang
        self.config = config or ""

    @staticmethod
    def _find_tesseract() -> Optional[str]:
        """Find the tesseract executable in common locations."""
        common_paths = [
            "/opt/homebrew/bin/tesseract",  # macOS with homebrew (Apple Silicon)
            "/usr/local/bin/tesseract",      # macOS with homebrew (Intel)
            "/usr/bin/tesseract",            # Linux
            "C:\\Program Files\\Tesseract-OCR\\tesseract.exe",  # Windows
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        # Try 'which' command
        try:
            result = os.popen("which tesseract").read().strip()
            if result:
                return result
        except:
            pass
        
        return None

    def extract_text(self, image_path: str | Path) -> OCRResult:
        """
        Extract text from an image file using Tesseract.

        Args:
            image_path: Path to the image file

        Returns:
            OCRResult: Extracted text and metadata
        """
        image_path = Path(image_path)

        if not image_path.exists():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang=self.lang, config=self.config)

            # Try to get confidence, but don't hang if it fails
            confidence = None
            try:
                data = pytesseract.image_to_data(
                    image, lang=self.lang, config=self.config, 
                    output_type=pytesseract.Output.DICT,
                    timeout=30  # 30 second timeout
                )
                # Calculate overall confidence from character-level confidences
                confidences = [int(conf) for conf in data["conf"] if int(conf) > 0]
                if confidences:
                    confidence = sum(confidences) / len(confidences) / 100.0
            except Exception:
                # If confidence fails, just continue without it
                pass

            return OCRResult(
                text=text,
                confidence=confidence,
                metadata={
                    "lang": self.lang,
                    "char_count": len(text),
                    "word_count": len(text.split()),
                },
                strategy_name=self.name,
            )
        except Exception as e:
            raise RuntimeError(f"Tesseract OCR failed: {e}")

    def extract_text_from_bytes(self, image_bytes: bytes) -> OCRResult:
        """
        Extract text from image bytes using Tesseract.

        Args:
            image_bytes: Image data as bytes

        Returns:
            OCRResult: Extracted text and metadata
        """
        try:
            image = Image.open(__import__("io").BytesIO(image_bytes))
            text = pytesseract.image_to_string(image, lang=self.lang, config=self.config)

            return OCRResult(
                text=text,
                confidence=None,
                metadata={
                    "lang": self.lang,
                    "char_count": len(text),
                    "word_count": len(text.split()),
                },
                strategy_name=self.name,
            )
        except Exception as e:
            raise RuntimeError(f"Tesseract OCR from bytes failed: {e}")
