#!/usr/bin/env python3
"""Direct OCR test - enhanced with colors, columns and progress bars"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from lease_sherpa.ocr_extractor import TesseractOCR, PDFProcessor

# ANSI color codes
class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    DIM = '\033[2m'
    WHITE = '\033[97m'

def print_progress_bar(current, total, length=30):
    """Print a progress bar"""
    percent = (current / total) * 100
    filled = int(length * current // total)
    bar = '█' * filled + '░' * (length - filled)
    return f"{Colors.GREEN}{bar}{Colors.END} {percent:5.1f}%"

def print_header():
    print(f"{Colors.BOLD}{Colors.CYAN}╔{'═' * 78}╗{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}║{' ' * 28}🔍 OCR EXTRACTION TEST{' ' * 28}║{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚{'═' * 78}╝{Colors.END}")

def print_section_header(title, icon="📊"):
    print(f"\n{Colors.BOLD}{Colors.YELLOW}┌─ {icon} {title} {'─' * (70 - len(title))}{Colors.END}")

def print_table_row(page, progress, chars, words, confidence=None):
    conf_str = f"{Colors.GREEN}{confidence:8.1%}{Colors.END}" if confidence else f"{Colors.DIM}{'—':>8s}{Colors.END}"
    print(f" {Colors.WHITE}{page:2d}{Colors.END} │ {progress} │ {Colors.MAGENTA}{chars:9,}{Colors.END} │ {Colors.CYAN}{words:7,}{Colors.END} │ {conf_str}")

print_header()

pdf_path = Path("data/test_docs/lease/lease-scan.pdf")
print(f"{Colors.BLUE}📄 PDF File:{Colors.END} {Colors.WHITE}{pdf_path}{Colors.END}")
print(f"{Colors.BLUE}📍 Status: {Colors.END}", end="")
if pdf_path.exists():
    print(f"{Colors.GREEN}✓ Found{Colors.END}")
else:
    print(f"{Colors.RED}✗ Not Found{Colors.END}")

try:
    print_section_header("Initialization", "⚙️")
    print(f" {Colors.YELLOW}↳ Initializing Tesseract OCR...{Colors.END}")
    ocr = TesseractOCR(lang="eng")
    print(f" {Colors.GREEN}✓ OCR Engine Ready{Colors.END}")
    
    # Convert PDF to images
    print(f" {Colors.YELLOW}↳ Converting PDF to images (200 DPI)...{Colors.END}")
    images = PDFProcessor.pdf_to_images(pdf_path, dpi=200)
    print(f" {Colors.GREEN}✓ Converted {len(images)} pages{Colors.END}")
    
    print_section_header("Page-by-Page Extraction", "📄")
    
    # Table headers
    print(f" {Colors.BOLD}{Colors.WHITE}Pg{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Progress':^38}{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Chars':>9}{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Words':>7}{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Conf':>8}{Colors.END}")
    print(f" {'─' * 2}─┼─{'─' * 38}─┼─{'─' * 9}─┼─{'─' * 7}─┼─{'─' * 8}")
    
    import tempfile
    import os
    import shutil
    
    temp_dir = tempfile.mkdtemp()
    total_chars = 0
    total_words = 0
    confidences = []
    pages_to_process = min(5, len(images))
    
    try:
        for page_num in range(1, pages_to_process + 1):
            image = images[page_num - 1]
            temp_path = os.path.join(temp_dir, f"page_{page_num:03d}.jpg")
            image.save(temp_path, "JPEG", quality=90)
            
            result = ocr.extract_text(temp_path)
            chars = len(result.text)
            words = len(result.text.split())
            total_chars += chars
            total_words += words
            
            confidence = result.confidence if result.confidence else None
            if confidence:
                confidences.append(confidence)
            
            progress = print_progress_bar(page_num, pages_to_process)
            print_table_row(page_num, progress, chars, words, confidence)
    
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    print_section_header("Summary Statistics", "📈")
    
    avg_chars = total_chars / pages_to_process if pages_to_process > 0 else 0
    avg_words = total_words / pages_to_process if pages_to_process > 0 else 0
    avg_conf = sum(confidences) / len(confidences) if confidences else None
    
    stats = [
        ("Pages Processed", f"{pages_to_process:,}", Colors.CYAN),
        ("Total Characters", f"{total_chars:,}", Colors.MAGENTA),
        ("Total Words", f"{total_words:,}", Colors.CYAN),
        ("Avg Chars/Page", f"{avg_chars:.0f}", Colors.YELLOW),
        ("Avg Words/Page", f"{avg_words:.0f}", Colors.YELLOW),
    ]
    
    if avg_conf is not None:
        stats.append(("OCR Confidence", f"{avg_conf:.1%}", Colors.GREEN))
    
    # Calculate word density for fun
    if total_chars > 0:
        density = total_words / total_chars * 100
        stats.append(("Word Density", f"{density:.1f}%", Colors.WHITE))
    
    for label, value, color in stats:
        print(f" {Colors.WHITE}{label:.<25}{Colors.END} {color}{value:>15s}{Colors.END}")
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}╔{'═' * 24}╗{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}║   ✅ TEST COMPLETE!   ║{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}╚{'═' * 24}╝{Colors.END}")
    
except Exception as e:
    print(f"\n{Colors.RED}✗ Error: {e}{Colors.END}")
    import traceback
    traceback.print_exc()

