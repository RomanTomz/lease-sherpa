# OCR Extractor

A standalone, production-ready OCR (Optical Character Recognition) package for extracting text from scanned PDFs. Supports multiple OCR strategies including Tesseract and DeepSeek Vision.

## Features

- 🚀 **Multi-Strategy OCR**: Choose between Tesseract (fast, offline) or DeepSeek Vision (intelligent, context-aware)
- 📄 **PDF Processing**: Efficient PDF to image conversion using PyMuPDF
- 🔧 **Extensible Design**: Easy to add new OCR strategies
- 📊 **Results Comparison**: Compare extraction results across strategies
- 📦 **Standalone Package**: Can be integrated into any Python application
- 🎯 **Production Ready**: Includes error handling, logging, and type hints

## Installation

### As a Package (Recommended)

```bash
# Install from local directory
pip install -e /path/to/ocr_extractor

# Or copy the ocr_extractor folder to your project and import directly
```

### Requirements

- Python 3.11+
- Tesseract OCR (for TesseractOCR strategy)
  - macOS: `brew install tesseract`
  - Ubuntu: `sudo apt-get install tesseract-ocr`
  - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

## Quick Start

### Basic Usage

```python
from ocr_extractor import TesseractOCR

# Extract text from a single image
ocr = TesseractOCR(lang="eng")
result = ocr.extract_text("path/to/image.jpg")
print(result.text)
print(f"Confidence: {result.confidence:.2%}")
```

### PDF Extraction

```python
from ocr_extractor import TesseractOCR, PDFProcessor

# Extract text from all pages of a PDF
ocr = TesseractOCR()
results = PDFProcessor.extract_text_from_pdf(
    "path/to/document.pdf",
    ocr,
    dpi=200  # Lower DPI = faster processing
)

for result in results:
    page_num = result.metadata["page_num"]
    print(f"Page {page_num}: {len(result.text)} characters")
```

### Comparing Strategies

```python
from ocr_extractor import (
    TesseractOCR,
    DeepSeekVisionOCR,
    PDFProcessor,
    OCRComparison,
)

pdf_path = "document.pdf"
strategies = [TesseractOCR(), DeepSeekVisionOCR()]

results = []
for strategy in strategies:
    page_results = PDFProcessor.extract_text_from_pdf(pdf_path, strategy)
    results.extend(page_results)

# Display comparison
OCRComparison.print_comparison(results)

# Save to files
OCRComparison.save_results(results, "output_directory")
```

## API Reference

### OCRStrategy (Abstract Base Class)

Base class for all OCR strategies.

**Methods:**
- `extract_text(image_path: str | Path) -> OCRResult` - Extract text from an image file
- `extract_text_from_bytes(image_bytes: bytes) -> OCRResult` - Extract text from image bytes

### TesseractOCR

Fast, offline OCR using Tesseract engine.

```python
ocr = TesseractOCR(lang="eng", config="--psm 6")
result = ocr.extract_text("image.jpg")
```

**Parameters:**
- `lang` (str): Language code. Default: "eng"
- `config` (str): Tesseract configuration options

### DeepSeekVisionOCR

Advanced AI-based vision OCR using DeepSeek API.

```python
ocr = DeepSeekVisionOCR(api_key="your_api_key")
result = ocr.extract_text("image.jpg")
```

**Parameters:**
- `api_key` (str): DeepSeek API key (or set DEEPSEEK_API_KEY env var)
- `model` (str): Model name. Default: "deepseek-vision"
- `base_url` (str): API endpoint. Default: "https://api.deepseek.com/v1"

### PDFProcessor

Utility for processing PDF files.

```python
# Convert PDF to images
images = PDFProcessor.pdf_to_images("document.pdf", dpi=200)

# Extract text from PDF
results = PDFProcessor.extract_text_from_pdf(
    "document.pdf",
    ocr_strategy,
    dpi=200
)
```

**Methods:**
- `pdf_to_images(pdf_path, output_dir=None, dpi=300)` - Convert PDF to images
- `extract_text_from_pdf(pdf_path, ocr_strategy, dpi=300)` - Extract text from PDF

### OCRResult

Data class containing OCR extraction result.

```python
@dataclass
class OCRResult:
    text: str
    confidence: Optional[float] = None
    metadata: dict[str, str] | None = None
    strategy_name: str = ""
```

### OCRComparison

Utilities for comparing and saving OCR results.

```python
# Compare results
comparison = OCRComparison.compare_strategies(results)

# Save results to files
saved_paths = OCRComparison.save_results(results, "output_dir")

# Display comparison
OCRComparison.print_comparison(results, show_text=True)
```

## Performance Tips

### DPI Settings
| DPI | Speed | Quality | Use Case |
|-----|-------|---------|----------|
| 150 | Very Fast | Lower | Quick previews |
| 200 | Fast | Good | Most scanned documents |
| 300 | Medium | Excellent | Official documents |
| 600+ | Slow | Maximum | High-precision required |

### Memory-Efficient Batch Processing

```python
# Process large PDFs in batches
images = PDFProcessor.pdf_to_images(pdf_path, dpi=200)
batch_size = 10

for i in range(0, len(images), batch_size):
    batch = images[i:i+batch_size]
    results = [ocr.extract_text(img) for img in batch]
    # Process batch
    print(f"Processed batch {i//batch_size + 1}")
```

### Tesseract Configuration

```python
# Different PSM (Page Segmentation Mode) options
ocr = TesseractOCR(config="--psm 6")  # Single block of text
ocr = TesseractOCR(config="--psm 11") # Sparse text
ocr = TesseractOCR(config="--oem 3")  # Use both legacy and LSTM models
```

## Integration Example

Example of integrating OCR Extractor into another application:

```python
# my_app/ocr_service.py
from pathlib import Path
from ocr_extractor import TesseractOCR, PDFProcessor

class DocumentProcessor:
    def __init__(self):
        self.ocr = TesseractOCR(lang="eng")
    
    def process_document(self, pdf_path: str) -> dict:
        """Process a document and extract text"""
        results = PDFProcessor.extract_text_from_pdf(
            pdf_path,
            self.ocr,
            dpi=200
        )
        
        return {
            "total_pages": len(results),
            "total_chars": sum(len(r.text) for r in results),
            "pages": [
                {
                    "page_num": r.metadata["page_num"],
                    "text": r.text,
                    "confidence": r.confidence,
                }
                for r in results
            ]
        }
```

## Troubleshooting

### Tesseract Not Found
```bash
# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

### Poor OCR Results
1. Increase DPI: `dpi=300` or higher
2. Ensure good document quality and lighting
3. Check text orientation
4. For complex layouts, try DeepSeek Vision

### Memory Issues
1. Process in batches
2. Reduce DPI
3. Limit number of pages processed at once

## Adding Custom Strategies

Create a new OCR strategy by extending `OCRStrategy`:

```python
from ocr_extractor import OCRStrategy, OCRResult

class MyCustomOCR(OCRStrategy):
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

## Dependencies

- **pytesseract** - Python wrapper for Tesseract
- **pymupdf** - Fast PDF processing
- **pillow** - Image processing
- **requests** - HTTP client for API calls
- **rich** - Terminal output formatting

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Version**: 1.0.0  
**Last Updated**: February 23, 2026
