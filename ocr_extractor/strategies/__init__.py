"""OCR Strategies module"""

from .tesseract import TesseractOCR
from .deepseek_vision import DeepSeekVisionOCR

__all__ = ["TesseractOCR", "DeepSeekVisionOCR"]
