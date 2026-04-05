"""Example 3: Comparing multiple OCR strategies"""

from pathlib import Path
from ocr_extractor import (
    TesseractOCR,
    DeepSeekVisionOCR,
    PDFProcessor,
    OCRComparison,
)

pdf_path = Path("path/to/your/document.pdf")

# Note: DeepSeek requires API key set in DEEPSEEK_API_KEY environment variable
strategies = [
    TesseractOCR(),
    # DeepSeekVisionOCR(),  # Uncomment if you have API key
]

results = []

# Extract with each strategy
for strategy in strategies:
    print(f"Extracting with {strategy.name}...")
    page_results = PDFProcessor.extract_text_from_pdf(
        pdf_path,
        strategy,
        dpi=200
    )
    results.extend(page_results)

# Compare results
print("\n" + "="*60)
print("Results Comparison")
print("="*60)
OCRComparison.print_comparison(results)

# Save to files
output_dir = Path("ocr_results")
saved_files = OCRComparison.save_results(results, output_dir)

print(f"\nResults saved to {output_dir}:")
for strategy_name, file_path in saved_files.items():
    print(f"  - {strategy_name}: {file_path}")
