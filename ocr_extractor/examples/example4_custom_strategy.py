"""Example 4: Custom OCR strategy implementation"""

from ocr_extractor import OCRStrategy, OCRResult
import pytesseract
from PIL import Image
from pathlib import Path

class CustomPreprocessingOCR(OCRStrategy):
    """Custom OCR with image preprocessing"""
    
    name = "Custom Preprocessing OCR"
    
    def __init__(self, lang="eng"):
        self.lang = lang
    
    def extract_text(self, image_path):
        """Extract with preprocessing"""
        from PIL import ImageEnhance, ImageFilter
        
        image_path = Path(image_path)
        image = Image.open(image_path)
        
        # Preprocessing: enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        enhanced = enhancer.enhance(1.5)
        
        # Apply slight blur to remove noise
        # enhanced = enhanced.filter(ImageFilter.GaussianBlur(radius=0.5))
        
        # Extract text
        text = pytesseract.image_to_string(enhanced, lang=self.lang)
        
        return OCRResult(
            text=text,
            confidence=None,
            metadata={
                "preprocessing": "contrast_enhancement",
                "lang": self.lang,
                "char_count": len(text),
                "word_count": len(text.split()),
            },
            strategy_name=self.name,
        )
    
    def extract_text_from_bytes(self, image_bytes):
        """Extract from bytes with preprocessing"""
        import io
        from PIL import ImageEnhance
        
        image = Image.open(io.BytesIO(image_bytes))
        
        # Preprocessing
        enhancer = ImageEnhance.Contrast(image)
        enhanced = enhancer.enhance(1.5)
        
        text = pytesseract.image_to_string(enhanced, lang=self.lang)
        
        return OCRResult(
            text=text,
            confidence=None,
            metadata={
                "preprocessing": "contrast_enhancement",
                "lang": self.lang,
            },
            strategy_name=self.name,
        )


# Usage example
if __name__ == "__main__":
    ocr = CustomPreprocessingOCR(lang="eng")
    result = ocr.extract_text("path/to/image.jpg")
    print(result.text)
