#!/usr/bin/env python3
"""Quick diagnostic script to test OCR pipeline components."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("1️⃣ Testing imports...")
try:
    from lease_sherpa.ocr_extractor import PDFProcessor, TesseractOCR
    print("✓ Imports successful")
except Exception as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

print("\n2️⃣ Testing Tesseract initialization...")
try:
    ocr = TesseractOCR(lang="eng")
    print(f"✓ TesseractOCR initialized")
except Exception as e:
    print(f"✗ Tesseract init failed: {e}")
    sys.exit(1)

pdf_path = Path("data/test_docs/lease/lease-scan.pdf")
if not pdf_path.exists():
    print(f"✗ PDF not found: {pdf_path}")
    sys.exit(1)

print(f"\n3️⃣ Testing PDF to images conversion...")
try:
    print(f"   Converting {pdf_path} to images (this may take a moment)...")
    images = PDFProcessor.pdf_to_images(pdf_path, dpi=150)  # Lower DPI for faster testing
    print(f"✓ Converted to {len(images)} images")
except Exception as e:
    print(f"✗ PDF conversion failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print(f"\n4️⃣ Testing single image OCR...")
try:
    if images:
        # Convert PIL Image to bytes
        import io
        img_bytes = io.BytesIO()
        images[0].save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        image_bytes = img_bytes.read()
        
        result = ocr.extract_text_from_bytes(image_bytes)
        print(f"✓ OCR extraction successful")
        print(f"   Text length: {len(result.text)} chars")
        print(f"   Confidence: {result.confidence}")
        if result.text:
            print(f"   Preview: {result.text[:100]}...")
except Exception as e:
    print(f"✗ OCR extraction failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n✅ All diagnostics passed!")
