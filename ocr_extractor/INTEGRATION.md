"""Integration guide for using ocr_extractor in other projects"""

# OCR Extractor Integration Guide

## Installation Methods

### Method 1: As a Local Package (Recommended)

Copy the `ocr_extractor` folder to your project:

```
your_project/
├── ocr_extractor/          # Copy the package here
│   ├── __init__.py
│   ├── core/
│   ├── strategies/
│   └── utils/
├── your_app.py
└── requirements.txt
```

Then import normally:
```python
from ocr_extractor import TesseractOCR, PDFProcessor
```

### Method 2: As an Installed Package

```bash
pip install /path/to/ocr_extractor
```

Or in your `requirements.txt`:
```
ocr-extractor @ file:///path/to/ocr_extractor
```

### Method 3: Via Git (if you publish to GitHub)

```bash
pip install git+https://github.com/yourusername/ocr-extractor.git
```

## Quick Integration Example

### 1. Web Application Integration (Flask)

```python
# app.py
from flask import Flask, request, jsonify
from pathlib import Path
from ocr_extractor import TesseractOCR, PDFProcessor

app = Flask(__name__)
ocr = TesseractOCR(lang="eng")

@app.route('/extract', methods=['POST'])
def extract_text():
    pdf_file = request.files['pdf']
    pdf_path = Path(f"uploads/{pdf_file.filename}")
    pdf_file.save(pdf_path)
    
    results = PDFProcessor.extract_text_from_pdf(pdf_path, ocr, dpi=200)
    
    return jsonify({
        "pages": len(results),
        "total_chars": sum(len(r.text) for r in results),
        "text": [r.text for r in results]
    })

if __name__ == '__main__':
    app.run()
```

### 2. FastAPI Integration

```python
# main.py
from fastapi import FastAPI, UploadFile
from pathlib import Path
import tempfile
from ocr_extractor import TesseractOCR, PDFProcessor

app = FastAPI()
ocr = TesseractOCR(lang="eng")

@app.post("/extract")
async def extract(file: UploadFile):
    with tempfile.TemporaryDirectory() as tmpdir:
        pdf_path = Path(tmpdir) / file.filename
        contents = await file.read()
        pdf_path.write_bytes(contents)
        
        results = PDFProcessor.extract_text_from_pdf(pdf_path, ocr, dpi=200)
        
        return {
            "pages": len(results),
            "total_characters": sum(len(r.text) for r in results),
            "results": [
                {
                    "page": r.metadata["page_num"],
                    "text": r.text[:500],  # First 500 chars
                }
                for r in results
            ]
        }
```

### 3. Data Processing Pipeline

```python
# pipeline.py
from pathlib import Path
from ocr_extractor import TesseractOCR, PDFProcessor, OCRComparison

def process_documents(pdf_dir: str, output_dir: str):
    """Process all PDFs in a directory"""
    ocr = TesseractOCR(lang="eng")
    pdf_files = Path(pdf_dir).glob("*.pdf")
    
    for pdf_file in pdf_files:
        print(f"Processing {pdf_file.name}...")
        
        results = PDFProcessor.extract_text_from_pdf(
            pdf_file,
            ocr,
            dpi=200
        )
        
        # Save results
        output_path = Path(output_dir) / pdf_file.stem
        output_path.mkdir(exist_ok=True)
        OCRComparison.save_results(results, output_path)
        
        # Generate report
        total_chars = sum(len(r.text) for r in results)
        print(f"  ✓ {len(results)} pages, {total_chars:,} characters")

if __name__ == "__main__":
    process_documents("/path/to/pdfs", "/path/to/output")
```

### 4. Django Integration

```python
# documents/views.py
from django.views import View
from django.http import JsonResponse
from pathlib import Path
from ocr_extractor import TesseractOCR, PDFProcessor

class ExtractTextView(View):
    def __init__(self):
        self.ocr = TesseractOCR(lang="eng")
    
    def post(self, request):
        pdf_file = request.FILES['document']
        pdf_path = Path(f"uploads/{pdf_file.name}")
        pdf_path.parent.mkdir(exist_ok=True)
        
        with open(pdf_path, 'wb') as f:
            for chunk in pdf_file.chunks():
                f.write(chunk)
        
        results = PDFProcessor.extract_text_from_pdf(pdf_path, self.ocr)
        
        return JsonResponse({
            "total_pages": len(results),
            "extracted_text": [r.text for r in results],
        })
```

### 5. Background Task Integration (Celery)

```python
# tasks.py
from celery import shared_task
from pathlib import Path
from ocr_extractor import TesseractOCR, PDFProcessor, OCRComparison

@shared_task
def extract_pdf_text(pdf_path: str, output_dir: str):
    """Background task for OCR extraction"""
    ocr = TesseractOCR(lang="eng")
    
    results = PDFProcessor.extract_text_from_pdf(pdf_path, ocr, dpi=200)
    
    output_path = Path(output_dir)
    saved_files = OCRComparison.save_results(results, output_path)
    
    return {
        "status": "completed",
        "pages": len(results),
        "output_files": [str(p) for p in saved_files.values()],
    }

# In your view
def start_extraction(request, document_id):
    document = Document.objects.get(id=document_id)
    extract_pdf_text.delay(str(document.pdf_path), "extracted_texts")
    return JsonResponse({"status": "processing"})
```

## Best Practices

### 1. Error Handling
```python
from ocr_extractor import TesseractOCR, PDFProcessor

ocr = TesseractOCR()

try:
    results = PDFProcessor.extract_text_from_pdf(pdf_path, ocr, dpi=200)
except FileNotFoundError:
    print("PDF file not found")
except RuntimeError as e:
    print(f"OCR extraction failed: {e}")
```

### 2. Configuration Management
```python
import os
from ocr_extractor import TesseractOCR, DeepSeekVisionOCR

# Use environment for configuration
language = os.getenv("OCR_LANGUAGE", "eng")
dpi = int(os.getenv("OCR_DPI", "200"))
strategy = os.getenv("OCR_STRATEGY", "tesseract")

if strategy == "tesseract":
    ocr = TesseractOCR(lang=language)
elif strategy == "deepseek":
    ocr = DeepSeekVisionOCR()
```

### 3. Performance Optimization
```python
# For large PDFs, process in batches
images = PDFProcessor.pdf_to_images(pdf_path, dpi=200)
batch_size = 10

for i in range(0, len(images), batch_size):
    batch = images[i:i+batch_size]
    # Process batch
```

### 4. Logging and Monitoring
```python
import logging
from ocr_extractor import PDFProcessor, TesseractOCR

logger = logging.getLogger(__name__)

ocr = TesseractOCR()
results = PDFProcessor.extract_text_from_pdf(pdf_path, ocr)

logger.info(f"Extracted {len(results)} pages")
logger.info(f"Total characters: {sum(len(r.text) for r in results)}")
for result in results:
    logger.debug(f"Page {result.metadata['page_num']}: {len(result.text)} characters")
```

## Dependencies
Your applications need to have these installed:
- Python 3.11+
- Tesseract (if using TesseractOCR)
- See setup.py for Python package dependencies

## Support
For issues or questions about integration:
1. Check the examples folder
2. Review the README.md
3. Check if Tesseract is properly installed
4. Verify API keys (for DeepSeek)

---

**OCR Extractor is ready for production use!**
