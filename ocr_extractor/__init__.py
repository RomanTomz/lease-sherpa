"""OCR Extractor - A standalone OCR package for text extraction from scanned PDFs"""

__version__ = "1.0.0"
__author__ = "Your Name"
__description__ = "Standalone OCR package supporting Tesseract and DeepSeek Vision"

from .core.base import OCRStrategy, OCRResult
from .core.pdf_processor import PDFProcessor
from .strategies.tesseract import TesseractOCR
from .strategies.deepseek_vision import DeepSeekVisionOCR
from .utils.comparison import OCRComparison, ComparisonResult

__all__ = [
    "OCRStrategy",
    "OCRResult",
    "PDFProcessor",
    "TesseractOCR",
    "DeepSeekVisionOCR",
    "OCRComparison",
    "ComparisonResult",
]
