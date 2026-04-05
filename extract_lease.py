#!/usr/bin/env python3
"""
Production OCR Lease Extractor

Extracts text from lease PDFs and saves to organized output folders.

Usage:
    python extract_lease.py <pdf_path>
    python extract_lease.py data/test_docs/lease/lease-scan.pdf

Output:
    output/YYYY-MM-DD_lease-name/
        lease-agreement.txt    # Extracted text
        metadata.json          # Extraction metadata
"""

import sys
import json
import tempfile
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from lease_sherpa.ocr_extractor import TesseractOCR, PDFProcessor

# ANSI color codes for clean output
class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    WHITE = '\033[97m'

def create_output_folder(pdf_path: Path, base_output: Path = None) -> Path:
    """Create organized output folder with date and name"""
    if base_output is None:
        base_output = Path("output")
    
    # Create base output directory if it doesn't exist
    base_output.mkdir(exist_ok=True)
    
    # Generate folder name: YYYY-MM-DD_pdf-name
    date_str = datetime.now().strftime("%Y-%m-%d")
    pdf_name = pdf_path.stem.lower().replace(" ", "-")
    folder_name = f"{date_str}_{pdf_name}"
    
    output_folder = base_output / folder_name
    
    # Handle existing folders by adding a counter
    counter = 1
    original_folder = output_folder
    while output_folder.exists():
        output_folder = Path(str(original_folder) + f"_{counter}")
        counter += 1
    
    output_folder.mkdir(parents=True, exist_ok=True)
    return output_folder

def extract_lease_text(pdf_path: Path, output_folder: Path, max_pages: Optional[int] = None) -> dict:
    """Extract text from lease PDF and save results"""
    
    print(f"{Colors.BOLD}{Colors.BLUE}🔍 Processing Lease PDF{Colors.END}")
    print(f"📄 File: {Colors.WHITE}{pdf_path.name}{Colors.END}")
    print(f"📁 Output: {Colors.CYAN}{output_folder}{Colors.END}")
    
    try:
        # Initialize OCR
        print(f"\n{Colors.YELLOW}⚙️  Initializing Tesseract OCR...{Colors.END}")
        ocr = TesseractOCR(lang="eng")
        
        # Convert PDF to images
        print(f"{Colors.YELLOW}🖼️  Converting PDF pages to images...{Colors.END}")
        images = PDFProcessor.pdf_to_images(pdf_path, dpi=200)
        
        # Limit pages if requested
        if max_pages and len(images) > max_pages:
            print(f"{Colors.YELLOW}⚠️  Processing first {max_pages} of {len(images)} pages{Colors.END}")
            images = images[:max_pages]
        
        print(f"{Colors.GREEN}✓ Ready to process {len(images)} pages{Colors.END}")
        
        # Process pages
        print(f"\n{Colors.BOLD}{Colors.BLUE}📄 Extracting Text:{Colors.END}")
        
        temp_dir = tempfile.mkdtemp()
        extracted_pages = []
        total_chars = 0
        total_words = 0
        confidences = []
        
        try:
            for page_num, image in enumerate(images, 1):
                temp_path = Path(temp_dir) / f"page_{page_num:03d}.jpg"
                image.save(temp_path, "JPEG", quality=90)
                
                print(f"  Page {page_num:2d}/{len(images)}... ", end="", flush=True)
                
                result = ocr.extract_text(temp_path)
                chars = len(result.text)
                words = len(result.text.split())
                
                total_chars += chars
                total_words += words
                extracted_pages.append(result.text)
                
                if result.confidence:
                    confidences.append(result.confidence)
                    print(f"{Colors.GREEN}✓{Colors.END} {chars:,} chars ({result.confidence:.1%} confidence)")
                else:
                    print(f"{Colors.GREEN}✓{Colors.END} {chars:,} chars")
        
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
        
        # Combine all text
        full_text = "\n\n".join(extracted_pages)
        
        # Save lease agreement text
        lease_file = output_folder / "lease-agreement.txt"
        with open(lease_file, 'w', encoding='utf-8') as f:
            f.write(full_text)
        
        # Create metadata
        metadata = {
            "extraction_date": datetime.now().isoformat(),
            "source_pdf": str(pdf_path),
            "total_pages": len(images),
            "total_characters": total_chars,
            "total_words": total_words,
            "average_chars_per_page": total_chars / len(images) if images else 0,
            "average_words_per_page": total_words / len(images) if images else 0,
        }
        
        if confidences:
            metadata.update({
                "ocr_confidence_avg": sum(confidences) / len(confidences),
                "ocr_confidence_min": min(confidences),
                "ocr_confidence_max": max(confidences),
            })
        
        # Save metadata
        metadata_file = output_folder / "metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        # Success summary
        print(f"\n{Colors.BOLD}{Colors.GREEN}✅ Extraction Complete!{Colors.END}")
        print(f"📄 Text saved: {Colors.WHITE}{lease_file}{Colors.END}")
        print(f"📊 Metadata: {Colors.WHITE}{metadata_file}{Colors.END}")
        
        print(f"\n{Colors.BOLD}📈 Summary:{Colors.END}")
        print(f"  Pages:      {Colors.CYAN}{len(images)}{Colors.END}")
        print(f"  Characters: {Colors.MAGENTA}{total_chars:,}{Colors.END}")
        print(f"  Words:      {Colors.CYAN}{total_words:,}{Colors.END}")
        
        if confidences:
            avg_conf = sum(confidences) / len(confidences)
            print(f"  Confidence: {Colors.GREEN}{avg_conf:.1%}{Colors.END}")
        
        return {
            "success": True,
            "output_folder": output_folder,
            "lease_file": lease_file,
            "metadata": metadata
        }
        
    except Exception as e:
        print(f"\n{Colors.RED}✗ Extraction failed: {e}{Colors.END}")
        return {
            "success": False,
            "error": str(e)
        }

def main():
    """Main CLI entry point"""
    if len(sys.argv) != 2:
        print(f"{Colors.RED}Usage: python extract_lease.py <pdf_path>{Colors.END}")
        print(f"\nExample:")
        print(f"  python extract_lease.py data/test_docs/lease/lease-scan.pdf")
        sys.exit(1)
    
    pdf_path = Path(sys.argv[1])
    
    # Validate input
    if not pdf_path.exists():
        print(f"{Colors.RED}✗ PDF file not found: {pdf_path}{Colors.END}")
        sys.exit(1)
    
    if pdf_path.suffix.lower() != '.pdf':
        print(f"{Colors.RED}✗ File must be a PDF: {pdf_path}{Colors.END}")
        sys.exit(1)
    
    # Create output folder
    try:
        output_folder = create_output_folder(pdf_path)
    except Exception as e:
        print(f"{Colors.RED}✗ Failed to create output folder: {e}{Colors.END}")
        sys.exit(1)
    
    # Extract text
    result = extract_lease_text(pdf_path, output_folder)
    
    if result["success"]:
        print(f"\n{Colors.BOLD}{Colors.GREEN}🎉 Successfully extracted lease text!{Colors.END}")
        print(f"📁 Results in: {Colors.CYAN}{result['output_folder']}{Colors.END}")
        sys.exit(0)
    else:
        print(f"\n{Colors.RED}💥 Extraction failed!{Colors.END}")
        sys.exit(1)

if __name__ == "__main__":
    main()