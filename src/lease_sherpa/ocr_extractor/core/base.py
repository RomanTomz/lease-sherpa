from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class OCRResult:
    """Result from OCR extraction"""

    text: str
    confidence: Optional[float] = None
    metadata: dict[str, str] | None = None
    strategy_name: str = ""


class OCRStrategy(ABC):
    """Abstract base class for OCR strategies"""

    name: str

    @abstractmethod
    def extract_text(self, image_path: str | Path) -> OCRResult:
        """
        Extract text from an image file.

        Args:
            image_path: Path to the image file

        Returns:
            OCRResult: Extracted text and metadata
        """
        pass

    @abstractmethod
    def extract_text_from_bytes(self, image_bytes: bytes) -> OCRResult:
        """
        Extract text from image bytes.

        Args:
            image_bytes: Image data as bytes

        Returns:
            OCRResult: Extracted text and metadata
        """
        pass
