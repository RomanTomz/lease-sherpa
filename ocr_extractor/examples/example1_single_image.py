"""Example 1: Basic single image extraction"""

from pathlib import Path
from ocr_extractor import TesseractOCR

# Create OCR instance
ocr = TesseractOCR(lang="eng")

# Extract text from an image
image_path = Path("path/to/your/image.jpg")
result = ocr.extract_text(str(image_path))

print(f"Extracted Text:\n{result.text}")
print(f"\nStatistics:")
print(f"  Characters: {len(result.text)}")
print(f"  Words: {len(result.text.split())}")
print(f"  Confidence: {result.confidence:.2%}")
