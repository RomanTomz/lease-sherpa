"""Core module"""

from .base import OCRStrategy, OCRResult
from .pdf_processor import PDFProcessor

__all__ = ["OCRStrategy", "OCRResult", "PDFProcessor"]
