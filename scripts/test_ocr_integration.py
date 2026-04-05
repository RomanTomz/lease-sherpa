#!/usr/bin/env python3
"""
OCR Testing and Validation Script for Lease-Sherpa Integration - Enhanced with colors and progress bars

Simple synchronous script for testing OCR extraction.

Usage:
    python test_ocr_integration.py --pdf <path_to_pdf>
    python test_ocr_integration.py --pdf <path_to_pdf> --reference <path_to_reference_text>
"""

import argparse
import json
import sys
import tempfile
import os
import shutil
from pathlib import Path
from typing import Optional, List, Dict, Any
from difflib import SequenceMatcher, unified_diff

from loguru import logger

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from lease_sherpa.ocr_extractor import (
    PDFProcessor,
    TesseractOCR,
    DeepSeekVisionOCR,
)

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


class OCRValidator:
    """Validate and compare OCR extraction results."""

    def __init__(self, output_dir: Path = Path("ocr_test_results"), max_pages: Optional[int] = None):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.max_pages = max_pages
        logger.add(
            self.output_dir / "ocr_test.log",
            rotation="500 MB",
            level="INFO"
        )

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity ratio between two texts (0-1)."""
        return SequenceMatcher(None, text1, text2).ratio()

    def test_strategy(
        self, 
        pdf_path: Path, 
        ocr_strategy,
        strategy_name: str = None
    ) -> Dict[str, Any]:
        """Test a single OCR strategy on a PDF."""
        
        if strategy_name is None:
            strategy_name = ocr_strategy.name

        logger.info(f"Testing strategy: {strategy_name}")
        print(f"\n⏳ Extracting text using {strategy_name}...", flush=True)

        try:
            import tempfile
            import os
            import shutil
            
            # Convert PDF to images
            images = PDFProcessor.pdf_to_images(pdf_path, dpi=200)
            
            # Limit pages if requested
            if self.max_pages and len(images) > self.max_pages:
                print(f"⚠️  Limiting to {self.max_pages} pages out of {len(images)}", flush=True)
                images = images[:self.max_pages]
            
            # Show per-page progress and accumulate stats
            total_chars = 0
            total_words = 0
            confidences = []
            page_stats = []
            temp_dir = tempfile.mkdtemp()
            
            print(f"\n{Colors.BOLD}{Colors.BLUE}📄 Processing {len(images)} pages:{Colors.END}")
            print(f"{Colors.BOLD}{Colors.WHITE} Page{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Progress':^25}{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Chars':>9}{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Words':>7}{Colors.END} │ {Colors.BOLD}{Colors.WHITE}{'Conf':>8}{Colors.END}")
            print(f" {'─' * 4}─┼─{'─' * 25}─┼─{'─' * 9}─┼─{'─' * 7}─┼─{'─' * 8}")
            
            try:
                for page_num, image in enumerate(images, 1):
                    temp_path = os.path.join(temp_dir, f"page_{page_num:03d}.jpg")
                    image.save(temp_path, "JPEG", quality=90)
                    
                    result = ocr_strategy.extract_text(temp_path)
                    
                    chars = len(result.text)
                    words = len(result.text.split())
                    confidence = result.confidence if result.confidence else None
                    
                    total_chars += chars
                    total_words += words
                    if confidence is not None:
                        confidences.append(confidence)
                    
                    page_stats.append({"page": page_num, "chars": chars, "words": words, "confidence": confidence})
                    
                    progress = print_progress_bar(page_num, len(images), length=25)
                    conf_str = f"{Colors.GREEN}{confidence:8.1%}{Colors.END}" if confidence else f"{Colors.DIM}{'—':>8s}{Colors.END}"
                    print(f" {Colors.WHITE}{page_num:4d}{Colors.END} │ {progress} │ {Colors.MAGENTA}{chars:9,}{Colors.END} │ {Colors.CYAN}{words:7,}{Colors.END} │ {conf_str}", flush=True)
            finally:
                shutil.rmtree(temp_dir, ignore_errors=True)
            
            # Combine all pages
            full_text = "\n\n".join([result.text for page_num, image in enumerate(images)])

            # Calculate average confidence
            avg_confidence = sum(confidences) / len(confidences) if confidences else None
            
            return {
                'strategy': strategy_name,
                'success': True,
                'text': full_text,
                'num_pages': len(images),
                'total_chars': total_chars,
                'total_words': total_words,
                'page_stats': page_stats,
                'average_confidence': avg_confidence,
                'error': None,
            }
        except Exception as e:
            logger.error(f"Strategy {strategy_name} failed: {e}")
            print(f"\n✗ {strategy_name} failed: {e}", flush=True)
            import traceback
            traceback.print_exc()
            return {
                'strategy': strategy_name,
                'success': False,
                'text': '',
                'error': str(e),
            }

    def validate_against_reference(
        self,
        pdf_path: Path,
        reference_path: Path,
        ocr_strategy=None
    ) -> Dict[str, Any]:
        """Validate OCR output against a reference text file."""
        
        # Load reference text
        with open(reference_path, 'r') as f:
            reference_text = f.read()

        logger.info(f"Loaded reference text from: {reference_path}")
        print(f"✓ Loaded reference: {len(reference_text)} characters", flush=True)

        # Use provided strategy or default Tesseract
        if ocr_strategy is None:
            ocr_strategy = TesseractOCR(lang="eng")

        # Extract text using OCR
        result = self.test_strategy(pdf_path, ocr_strategy)

        if not result['success']:
            logger.error(f"OCR extraction failed: {result['error']}")
            return {'success': False, 'error': result['error']}

        extracted_text = result['text']

        # Generate validation report
        print("📊 Comparing OCR output with reference...", flush=True)
        
        similarity = self.calculate_similarity(reference_text, extracted_text)
        
        report_path = self.output_dir / f"{pdf_path.stem}_validation_report.txt"
        
        # Save detailed report
        with open(report_path, 'w') as f:
            f.write(f"OCR Validation Report\n")
            f.write(f"{'=' * 80}\n\n")
            f.write(f"Similarity Ratio: {similarity:.2%}\n")
            f.write(f"Reference Length: {len(reference_text)} characters\n")
            f.write(f"Extracted Length: {len(extracted_text)} characters\n")
            f.write(f"Length Difference: {len(extracted_text) - len(reference_text)} characters\n\n")

        logger.info(f"Validation report saved to {report_path}")
        logger.info(f"Similarity: {similarity:.2%}")

        return {
            'success': True,
            'strategy': result['strategy'],
            'similarity': similarity,
            'reference_length': len(reference_text),
            'extracted_length': len(extracted_text),
            'ocr_result': result,
            'report_path': str(report_path),
        }

    def compare_strategies(self, pdf_path: Path) -> Dict[str, Any]:
        """Compare multiple OCR strategies on the same PDF."""
        
        logger.info(f"Comparing OCR strategies on: {pdf_path}")
        print(f"\n🔄 Comparing OCR strategies on: {pdf_path.name}", flush=True)

        strategies = [
            TesseractOCR(lang="eng"),
        ]

        # Optional: Add DeepSeek if API key is available
        try:
            deepseek = DeepSeekVisionOCR()
            strategies.append(deepseek)
        except ValueError:
            logger.info("DeepSeek Vision API key not configured, skipping")

        results = {}
        for strategy in strategies:
            print(f"  Testing {strategy.name}...", flush=True)
            result = self.test_strategy(pdf_path, strategy, strategy.name)
            results[strategy.name] = result

        # Generate comparison report
        report_path = self.output_dir / f"{pdf_path.stem}_comparison.json"
        with open(report_path, 'w') as f:
            # Convert for JSON serialization
            json_results = {}
            for strategy, result in results.items():
                json_result = result.copy()
                if 'text' in json_result:
                    json_result['text'] = json_result['text'][:500] + "..."  # Truncate for display
                json_results[strategy] = json_result
            json.dump(json_results, f, indent=2)

        logger.info(f"Comparison report saved to {report_path}")

        return results


def main():
    parser = argparse.ArgumentParser(
        description='OCR Integration Testing and Validation for Lease-Sherpa',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Test OCR extraction
  python test_ocr_integration.py --pdf lease.pdf

  # Validate against reference text
  python test_ocr_integration.py --pdf lease.pdf --reference lease_reference.txt

  # Compare multiple OCR strategies
  python test_ocr_integration.py --compare-strategies --pdf lease.pdf
        """
    )

    parser.add_argument('--pdf', type=Path, help='Path to PDF file to test')
    parser.add_argument('--reference', type=Path, help='Path to reference text file for validation')
    parser.add_argument('--compare-strategies', action='store_true', help='Compare multiple OCR strategies')
    parser.add_argument('--output-dir', type=Path, default=Path('ocr_test_results'), help='Output directory for results')
    parser.add_argument('--max-pages', type=int, default=None, help='Max pages to process (for testing)')

    args = parser.parse_args()

    # Validate arguments
    if not args.pdf:
        parser.print_help()
        print("\nError: --pdf argument is required")
        sys.exit(1)

    if not args.pdf.exists():
        print(f"Error: PDF file not found: {args.pdf}")
        sys.exit(1)

    validator = OCRValidator(output_dir=args.output_dir, max_pages=args.max_pages)

    logger.info(f"Starting OCR testing with PDF: {args.pdf}")
    logger.info(f"Output directory: {args.output_dir}")

    if args.reference:
        if not args.reference.exists():
            print(f"Error: Reference file not found: {args.reference}")
            sys.exit(1)
        
        logger.info("Running validation against reference text")
        result = validator.validate_against_reference(args.pdf, args.reference)
        
        if result['success']:
            print("\n" + "=" * 70, flush=True)
            print("✓ Validation Complete", flush=True)
            print("=" * 70, flush=True)
            print(f"\n📊 Accuracy Metrics:", flush=True)
            print(f"  Strategy:        {result['strategy']}", flush=True)
            print(f"  Similarity:      {result['similarity']:.2%}", flush=True)
            print(f"  Reference Chars: {result['reference_length']:,}", flush=True)
            print(f"  Extracted Chars: {result['extracted_length']:,}", flush=True)
            print(f"  Difference:      {result['extracted_length'] - result['reference_length']:+,} chars", flush=True)
            print(f"  Report:          {result['report_path']}", flush=True)
            print("=" * 70, flush=True)
        else:
            print(f"\n✗ Validation Failed: {result['error']}", flush=True)
            sys.exit(1)

    elif args.compare_strategies:
        logger.info("Comparing OCR strategies")
        results = validator.compare_strategies(args.pdf)
        
        print("\n" + "=" * 70, flush=True)
        print("✓ Strategy Comparison Complete", flush=True)
        print(f"{Colors.CYAN}{'═' * 70}{Colors.END}", flush=True)
        for strategy, result in results.items():
            if result['success']:
                print(f"\n{Colors.BOLD}{Colors.GREEN}📈 {strategy}:{Colors.END}", flush=True)
                print(f"    Pages:     {Colors.CYAN}{result['num_pages']}{Colors.END}", flush=True)
                print(f"    Chars:     {Colors.MAGENTA}{result['total_chars']:,}{Colors.END}", flush=True)
                print(f"    Words:     {Colors.CYAN}{result['total_words']:,}{Colors.END}", flush=True)
                if result['average_confidence']:
                    print(f"    Conf:      {Colors.GREEN}{result['average_confidence']:.1%}{Colors.END}", flush=True)
            else:
                print(f"\n{Colors.RED}❌ {strategy}: FAILED ({result['error']}){Colors.END}", flush=True)
        print(f"{Colors.CYAN}{'═' * 70}{Colors.END}", flush=True)

    else:
        logger.info("Running basic OCR extraction")
        result = validator.test_strategy(args.pdf, TesseractOCR(lang="eng"))
        
        if result['success']:
            print(f"\n{Colors.CYAN}{'═' * 70}{Colors.END}", flush=True)
            print(f"{Colors.BOLD}{Colors.GREEN}✓ OCR Extraction Complete{Colors.END}", flush=True)
            print(f"{Colors.CYAN}{'═' * 70}{Colors.END}", flush=True)
            print(f"\n{Colors.BOLD}{Colors.BLUE}📊 Summary Statistics:{Colors.END}", flush=True)
            print(f"  Strategy:        {Colors.WHITE}{result['strategy']}{Colors.END}", flush=True)
            print(f"  Total Pages:     {Colors.CYAN}{result['num_pages']}{Colors.END}", flush=True)
            print(f"  Total Chars:     {Colors.MAGENTA}{result['total_chars']:,}{Colors.END}", flush=True)
            print(f"  Total Words:     {Colors.CYAN}{result['total_words']:,}{Colors.END}", flush=True)
            avg_chars_per_page = result['total_chars'] / result['num_pages'] if result['num_pages'] > 0 else 0
            print(f"  Avg Chars/Page:  {Colors.YELLOW}{avg_chars_per_page:.0f}{Colors.END}", flush=True)
            if result['average_confidence']:
                print(f"  OCR Confidence:  {Colors.GREEN}{result['average_confidence']:.1%}{Colors.END}", flush=True)
                
                # Show per-page confidence breakdown if available
                page_confidences = [p.get('confidence') for p in result.get('page_stats', []) if p.get('confidence') is not None]
                if page_confidences:
                    min_conf = min(page_confidences)
                    max_conf = max(page_confidences)
                    print(f"  Conf Range:      {Colors.YELLOW}{min_conf:.1%} - {max_conf:.1%}{Colors.END}", flush=True)
            
            # Optional: Show reference comparison if file exists (for validation purposes)
            ref_path = args.pdf.with_suffix(args.pdf.suffix + ".txt")
            if ref_path.exists():
                print(f"\n{Colors.BOLD}{Colors.DIM}📋 Reference Validation:{Colors.END}", flush=True)
                with open(ref_path, 'r') as f:
                    reference_text = f.read()
                similarity = validator.calculate_similarity(reference_text, result['text'])
                print(f"  Similarity:      {Colors.DIM}{similarity:.1%}{Colors.END}", flush=True)
            
            print(f"{Colors.CYAN}{'═' * 70}{Colors.END}", flush=True)
        else:
            print(f"\n{Colors.RED}✗ OCR Failed: {result['error']}{Colors.END}", flush=True)
            sys.exit(1)

    logger.info("Testing complete")
    print(f"\n{Colors.BOLD}{Colors.GREEN}✓ Done!{Colors.END}", flush=True)


if __name__ == "__main__":
    main()
