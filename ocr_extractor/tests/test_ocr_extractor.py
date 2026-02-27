"""Tests for OCR Extractor"""

import pytest
from pathlib import Path
from ocr_extractor import (
    TesseractOCR,
    OCRResult,
    PDFProcessor,
    OCRComparison,
)


class TestOCRResult:
    """Test OCRResult dataclass"""
    
    def test_ocr_result_creation(self):
        """Test creating OCR result"""
        result = OCRResult(
            text="Hello World",
            confidence=0.95,
            strategy_name="TestOCR"
        )
        
        assert result.text == "Hello World"
        assert result.confidence == 0.95
        assert result.strategy_name == "TestOCR"
    
    def test_ocr_result_with_metadata(self):
        """Test OCR result with metadata"""
        metadata = {"page_num": "1", "lang": "eng"}
        result = OCRResult(
            text="Test",
            metadata=metadata,
            strategy_name="TestOCR"
        )
        
        assert result.metadata["page_num"] == "1"


class TestTesseractOCR:
    """Test Tesseract OCR strategy"""
    
    def test_tesseract_creation(self):
        """Test creating Tesseract OCR instance"""
        ocr = TesseractOCR(lang="eng")
        assert ocr.name == "Tesseract"
        assert ocr.lang == "eng"
    
    def test_tesseract_with_config(self):
        """Test Tesseract with custom config"""
        ocr = TesseractOCR(lang="eng", config="--psm 6")
        assert ocr.config == "--psm 6"


class TestOCRComparison:
    """Test OCR comparison utilities"""
    
    def test_comparison_creation(self):
        """Test creating comparison result"""
        results = [
            OCRResult(text="Hello World", strategy_name="Strategy1"),
            OCRResult(text="Hello", strategy_name="Strategy2"),
        ]
        
        comparison = OCRComparison.compare_strategies(results)
        
        assert len(comparison.strategy_names) == 2
        assert comparison.lengths["Strategy1"] == 11
        assert comparison.lengths["Strategy2"] == 5
    
    def test_comparison_stats(self):
        """Test comparison statistics"""
        result = OCRResult(
            text="Hello World Test",
            strategy_name="Test"
        )
        
        comparison = OCRComparison.compare_strategies([result])
        
        assert comparison.lengths["Test"] == 16
        assert comparison.words["Test"] == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
