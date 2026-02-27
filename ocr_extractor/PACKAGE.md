# OCR Extractor - Package Structure

## Overview

This is a production-ready, standalone OCR package that can be integrated into any Python application. It's completely self-contained and reusable.

## Package Structure

```
ocr_extractor/
├── __init__.py              # Package entry point - all public APIs
├── core/
│   ├── __init__.py
│   ├── base.py              # Abstract OCRStrategy and OCRResult
│   └── pdf_processor.py     # PDF processing with PyMuPDF
├── strategies/
│   ├── __init__.py
│   ├── tesseract.py         # TesseractOCR implementation
│   └── deepseek_vision.py   # DeepSeekVisionOCR implementation
├── utils/
│   ├── __init__.py
│   └── comparison.py        # Result comparison and saving
├── examples/                # Usage examples
│   ├── example1_single_image.py
│   ├── example2_pdf_extraction.py
│   ├── example3_compare_strategies.py
│   ├── example4_custom_strategy.py
│   └── example5_service_integration.py
├── tests/                   # Test suite
│   ├── __init__.py
│   ├── conftest.py
│   └── test_ocr_extractor.py
├── README.md                # Package documentation
├── INTEGRATION.md           # Integration guide for other projects
├── LICENSE                  # MIT License
├── setup.py                 # Setup configuration
├── pyproject.toml           # Modern packaging configuration
└── MANIFEST.in              # Package manifest
```

## Quick Start

### 1. Copy to Your Project

```bash
cp -r ocr_extractor /path/to/your/project/
cd /path/to/your/project
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
# Or install individually:
pip install pytesseract pymupdf pillow requests rich
```

### 3. Basic Usage

```python
from ocr_extractor import TesseractOCR, PDFProcessor

# Single image
ocr = TesseractOCR()
result = ocr.extract_text("image.jpg")
print(result.text)

# PDF extraction
results = PDFProcessor.extract_text_from_pdf("document.pdf", ocr, dpi=200)
```

## Key Features

✅ **Multi-Strategy Support** - Tesseract and DeepSeek Vision OCR
✅ **Fast PDF Processing** - Uses PyMuPDF for speed
✅ **Extensible** - Easy to add custom OCR strategies
✅ **Type-Safe** - Full type hints throughout
✅ **Production Ready** - Error handling, logging support
✅ **Well Documented** - README, examples, tests
✅ **Reusable** - Designed for integration

## Installation Methods

### Method 1: Local Copy (Simplest)
```python
# If ocr_extractor is in your project
from ocr_extractor import TesseractOCR
```

### Method 2: Pip Install (Recommended for distribution)
```bash
pip install /path/to/ocr_extractor
# Then:
from ocr_extractor import TesseractOCR
```

### Method 3: Editable Install (For development)
```bash
pip install -e /path/to/ocr_extractor
```

## Files at a Glance

| File | Purpose |
|------|---------|
| `__init__.py` | Public API - import everything from here |
| `core/base.py` | Abstract classes and data structures |
| `core/pdf_processor.py` | PDF to image conversion and text extraction |
| `strategies/tesseract.py` | Tesseract OCR implementation |
| `strategies/deepseek_vision.py` | DeepSeek Vision API implementation |
| `utils/comparison.py` | Compare and save OCR results |
| `examples/` | 5 ready-to-use examples |
| `tests/` | Unit tests |
| `README.md` | Full documentation |
| `INTEGRATION.md` | Guide for integrating into other apps |

## Dependencies

Core dependencies:
- `pytesseract` - Python wrapper for Tesseract
- `pymupdf` - Fast PDF processing
- `pillow` - Image handling
- `requests` - HTTP requests for APIs
- `rich` - Beautiful terminal output

Optional:
- `pytest` - For running tests
- `black` - Code formatting
- `mypy` - Type checking

## Adding Custom OCR Strategies

```python
from ocr_extractor import OCRStrategy, OCRResult

class MyOCR(OCRStrategy):
    name = "My Custom OCR"
    
    def extract_text(self, image_path):
        # Your implementation
        return OCRResult(
            text="extracted text",
            confidence=0.95,
            strategy_name=self.name
        )
    
    def extract_text_from_bytes(self, image_bytes):
        # Your implementation
        return OCRResult(...)
```

## Examples Included

1. **example1_single_image.py** - Extract text from a single image
2. **example2_pdf_extraction.py** - Extract text from entire PDF
3. **example3_compare_strategies.py** - Compare multiple OCR strategies
4. **example4_custom_strategy.py** - Create custom OCR strategy
5. **example5_service_integration.py** - Integrate into larger application

## Testing

```bash
cd ocr_extractor
pytest tests/ -v
```

## Compatibility

- Python: 3.11+
- OS: macOS, Linux, Windows
- Tesseract: Latest versions

## License

MIT License - See LICENSE file

---

**Ready to use! Start with the examples or INTEGRATION.md guide.**
