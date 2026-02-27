"""Example 2: PDF extraction with Tesseract"""

from pathlib import Path
from ocr_extractor import TesseractOCR, PDFProcessor

# Create OCR instance
ocr = TesseractOCR(lang="eng")

# Extract text from all pages
pdf_path = Path("path/to/your/document.pdf")
results = PDFProcessor.extract_text_from_pdf(
    pdf_path,
    ocr,
    dpi=200  # Lower DPI for faster processing
)

print(f"Extracted {len(results)} pages\n")

# Display summary
for result in results:
    page_num = result.metadata["page_num"]
    print(f"Page {page_num}: {len(result.text)} chars, {len(result.text.split())} words")

# Access text from specific page
print(f"\n--- Page 1 Text (first 200 chars) ---")
print(results[0].text[:200] + "...")
