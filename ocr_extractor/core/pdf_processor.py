"""PDF processing module using PyMuPDF for fast conversion"""

from pathlib import Path
from typing import Optional

import fitz  # PyMuPDF
from PIL import Image
import io

from .base import OCRResult, OCRStrategy


class PDFProcessor:
    """Utility for processing PDF files using PyMuPDF"""

    @staticmethod
    def pdf_to_images(
        pdf_path: str | Path, output_dir: str | Path | None = None, dpi: int = 300
    ) -> list[Image.Image] | list[Path]:
        """
        Convert PDF to images using PyMuPDF for speed.

        Args:
            pdf_path: Path to PDF file
            output_dir: Optional directory to save images. If provided, returns list of Paths.
                       If None, returns list of PIL Images in memory.
            dpi: DPI for conversion (default: 300 for scanned docs)

        Returns:
            List of PIL Images or Paths to saved images
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        # PyMuPDF uses a zoom factor instead of DPI
        # Standard PDF is 72 DPI, so zoom = dpi / 72
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)

        doc = fitz.open(str(pdf_path))
        images = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            # Render page to image
            pix = page.get_pixmap(matrix=mat, alpha=False)
            # Convert to PIL Image
            img_data = pix.tobytes("ppm")
            image = Image.open(io.BytesIO(img_data))
            images.append(image)

        doc.close()

        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)

            saved_paths = []
            for i, image in enumerate(images):
                output_path = output_dir / f"page_{i + 1:03d}.jpg"
                image.save(str(output_path), "JPEG", quality=95)
                saved_paths.append(output_path)

            return saved_paths

        return images

    @staticmethod
    def extract_text_from_pdf(
        pdf_path: str | Path,
        ocr_strategy: OCRStrategy,
        dpi: int = 300,
    ) -> list[OCRResult]:
        """
        Extract text from all pages of a PDF using specified OCR strategy.

        Args:
            pdf_path: Path to PDF file
            ocr_strategy: OCR strategy to use
            dpi: DPI for conversion (default: 300)

        Returns:
            List of OCRResult objects, one per page
        """
        import tempfile
        import os

        images = PDFProcessor.pdf_to_images(pdf_path, dpi=dpi)
        results = []
        temp_dir = tempfile.mkdtemp()

        try:
            for page_num, image in enumerate(images, 1):
                # Save image temporarily
                temp_path = os.path.join(temp_dir, f"page_{page_num:03d}.jpg")
                image.save(temp_path, "JPEG", quality=95)

                result = ocr_strategy.extract_text(temp_path)
                result.metadata = {
                    **(result.metadata or {}),
                    "page_num": str(page_num),
                }
                results.append(result)
        finally:
            # Clean up temp directory
            import shutil

            shutil.rmtree(temp_dir, ignore_errors=True)

        return results
