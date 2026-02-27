"""Example 5: Integration into a larger application"""

from pathlib import Path
from dataclasses import dataclass
from ocr_extractor import TesseractOCR, PDFProcessor, OCRComparison


@dataclass
class DocumentExtractionResult:
    """Result from document extraction service"""
    document_path: str
    total_pages: int
    total_characters: int
    total_words: int
    text_file: str
    pages: list[dict]


class DocumentExtractionService:
    """Service for extracting text from documents"""
    
    def __init__(self, output_dir: str = "extracted_documents"):
        self.ocr = TesseractOCR(lang="eng")
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def extract_from_pdf(self, pdf_path: str, dpi: int = 200) -> DocumentExtractionResult:
        """
        Extract text from a PDF document
        
        Args:
            pdf_path: Path to PDF file
            dpi: DPI for PDF conversion
            
        Returns:
            DocumentExtractionResult with extraction details
        """
        pdf_path = Path(pdf_path)
        
        # Extract text
        results = PDFProcessor.extract_text_from_pdf(
            pdf_path,
            self.ocr,
            dpi=dpi
        )
        
        # Save results
        saved_files = OCRComparison.save_results(results, self.output_dir)
        text_file = saved_files.get(self.ocr.name, "")
        
        # Prepare result
        total_chars = sum(len(r.text) for r in results)
        total_words = sum(len(r.text.split()) for r in results)
        
        pages = [
            {
                "page_num": r.metadata.get("page_num"),
                "characters": len(r.text),
                "words": len(r.text.split()),
                "confidence": r.confidence,
            }
            for r in results
        ]
        
        return DocumentExtractionResult(
            document_path=str(pdf_path),
            total_pages=len(results),
            total_characters=total_chars,
            total_words=total_words,
            text_file=str(text_file),
            pages=pages,
        )


# Usage example
if __name__ == "__main__":
    service = DocumentExtractionService(output_dir="extracted_docs")
    
    result = service.extract_from_pdf("path/to/document.pdf")
    
    print(f"Document: {result.document_path}")
    print(f"Pages: {result.total_pages}")
    print(f"Total Characters: {result.total_characters:,}")
    print(f"Total Words: {result.total_words:,}")
    print(f"Saved to: {result.text_file}")
    print("\nPage Details:")
    for page in result.pages:
        print(f"  Page {page['page_num']}: {page['characters']} chars")
