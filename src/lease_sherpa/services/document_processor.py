"""
Document processing service for extracting and analyzing lease documents.
"""

import os
import uuid
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

import pypdf
from docx import Document
from loguru import logger

from ..core.config import settings
from ..models import (
    DocumentType,
    LeaseDocument,
    PropertyDetails,
    PropertyType,
    SharedOwnershipDetails,
    TenureType
)
from ..ocr_extractor import (
    PDFProcessor,
    TesseractOCR,
    OCRStrategy,
)


class DocumentProcessor:
    """Service for processing various document types and extracting structured information."""
    
    def __init__(self, ocr_strategy: Optional[OCRStrategy] = None):
        self.supported_extensions = {'.pdf', '.docx', '.doc', '.txt'}
        # Use provided OCR strategy or default to Tesseract if OCR is enabled
        if ocr_strategy:
            self.ocr_strategy = ocr_strategy
        elif settings.ocr_enabled:
            try:
                self.ocr_strategy = TesseractOCR(lang=settings.ocr_language)
                logger.info(f"Initialized Tesseract OCR with language: {settings.ocr_language}")
            except Exception as e:
                logger.warning(f"Failed to initialize Tesseract OCR: {e}. OCR fallback disabled.")
                self.ocr_strategy = None
        else:
            self.ocr_strategy = None
        
        logger.info("DocumentProcessor initialized")
    
    def set_ocr_strategy(self, ocr_strategy: OCRStrategy) -> None:
        """Set a different OCR strategy at runtime."""
        self.ocr_strategy = ocr_strategy
        logger.info(f"OCR strategy changed to: {ocr_strategy.name}")
    
    async def extract_text(self, file_path: str) -> str:
        """Extract text content from various document formats."""
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        if extension not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {extension}")
        
        logger.info(f"Extracting text from {file_path}")
        
        try:
            if extension == '.pdf':
                return await self._extract_from_pdf(str(file_path))
            elif extension in ['.docx', '.doc']:
                return await self._extract_from_docx(str(file_path))
            elif extension == '.txt':
                return await self._extract_from_txt(str(file_path))
            else:
                raise ValueError(f"Extraction not implemented for {extension}")
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise
    
    async def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF files."""
        text_content = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = pypdf.PdfReader(file)

            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        text_content.append(f"--- Page {page_num + 1} ---\n{page_text}")
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                    continue

        extracted_text = "\n\n".join(text_content)
        if extracted_text.strip():
            return extracted_text

        logger.warning("No extractable text found in PDF via pypdf; attempting OCR fallback if enabled")
        ocr_text = await self._extract_pdf_text_with_ocr(file_path)
        if ocr_text.strip():
            return ocr_text

        raise ValueError(
            "No text could be extracted from the PDF. The file may be scanned/image-based "
            "and OCR is not enabled/configured. Enable OCR or provide a text-based PDF."
        )
    

    async def _extract_pdf_text_with_ocr(self, file_path: str) -> str:
        """Extract text from image-based PDFs using multi-strategy OCR.
        
        Uses the configured OCR strategy (default: Tesseract) to extract text from
        scanned PDFs. Falls back gracefully if OCR is not available.
        """
        if not self.ocr_strategy:
            logger.warning("OCR strategy not configured. Skipping OCR extraction.")
            return ""

        try:
            logger.info(f"Attempting OCR extraction using {self.ocr_strategy.name}")
            
            # Use the new PDFProcessor for clean PDF to OCR conversion
            ocr_results = PDFProcessor.extract_text_from_pdf(
                file_path,
                self.ocr_strategy,
                dpi=300  # High DPI for better OCR accuracy
            )
            
            if not ocr_results:
                logger.warning("OCR produced no results")
                return ""
            
            # Combine results from all pages
            text_content = []
            for result in ocr_results:
                page_num = result.metadata.get("page_num", "?") if result.metadata else "?"
                if result.text.strip():
                    text_content.append(f"--- OCR Page {page_num} (Confidence: {result.confidence:.1%}) ---\n{result.text}")
            
            combined_text = "\n\n".join(text_content)
            
            if combined_text.strip():
                logger.info(f"OCR extraction successful: {len(combined_text)} characters extracted")
                return combined_text
            else:
                logger.warning("OCR extraction produced empty results")
                return ""
                
        except Exception as exc:
            logger.error(f"OCR extraction failed with {self.ocr_strategy.name}: {exc}")
            return ""

    async def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX files."""
        doc = Document(file_path)
        paragraphs = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)
        
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    paragraphs.append(f"TABLE: {row_text}")
        
        return "\n\n".join(paragraphs)
    
    async def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from plain text files."""
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    
    async def extract_property_details(self, text: str) -> Optional[PropertyDetails]:
        """Extract structured property details from document text."""
        
        # This is a simplified extraction - in practice, you'd use more sophisticated
        # NLP techniques, regex patterns, or ML models
        
        property_details = {
            'address': self._extract_address(text),
            'property_type': self._extract_property_type(text),
            'tenure_type': self._extract_tenure_type(text),
            'lease_start_date': self._extract_lease_start_date(text),
            'lease_end_date': self._extract_lease_end_date(text),
            'ground_rent': self._extract_ground_rent(text),
            'service_charge': self._extract_service_charge(text)
        }
        
        # PropertyDetails requires address, property_type and tenure_type.
        required_fields = ('address', 'property_type', 'tenure_type')
        if all(property_details[field] is not None for field in required_fields):
            return PropertyDetails(**{k: v for k, v in property_details.items() if v is not None})

        return None
    
    async def extract_shared_ownership_details(self, text: str) -> Optional[SharedOwnershipDetails]:
        """Extract shared ownership specific details from document text."""
        
        # Look for shared ownership indicators
        so_indicators = [
            'shared ownership', 'shared equity', 'partial ownership',
            'staircasing', 'nominee', 'housing association'
        ]
        
        if not any(indicator.lower() in text.lower() for indicator in so_indicators):
            return None
        
        so_details = {
            'share_percentage': self._extract_share_percentage(text),
            'property_value': self._extract_property_value(text),
            'monthly_rent': self._extract_monthly_rent(text),
            'staircasing_allowed': self._check_staircasing_allowed(text),
            'minimum_staircasing_percentage': self._extract_min_staircasing(text)
        }
        
        # Only create if we have essential shared ownership information
        if so_details['share_percentage'] is not None:
            return SharedOwnershipDetails(**{k: v for k, v in so_details.items() if v is not None})
        
        return None
    
    async def identify_key_clauses(self, text: str) -> List[Dict[str, Any]]:
        """Identify and extract key clauses from lease text."""
        
        key_clause_patterns = {
            'repairs': ['repair', 'maintenance', 'decoration', 'upkeep'],
            'service_charges': ['service charge', 'maintenance charge', 'estate charge'],
            'ground_rent': ['ground rent', 'annual rent'],
            'use_restrictions': ['not to use', 'prohibited', 'restriction'],
            'assignment': ['assignment', 'transfer', 'sale'],
            'subletting': ['sublet', 'underlet', 'sub-tenancy'],
            'alterations': ['alteration', 'improvement', 'modification'],
            'staircasing': ['staircasing', 'additional shares', 'further acquisition']
        }
        
        identified_clauses = []
        
        # Split text into potential clause sections
        sections = self._split_into_sections(text)
        
        for section in sections:
            for clause_type, keywords in key_clause_patterns.items():
                if any(keyword.lower() in section.lower() for keyword in keywords):
                    clause_info = {
                        'clause_type': clause_type,
                        'text': section[:500],  # Truncate for summary
                        'keywords_matched': [kw for kw in keywords if kw.lower() in section.lower()],
                        'importance': self._assess_clause_importance(section, clause_type)
                    }
                    identified_clauses.append(clause_info)
        
        # Sort by importance and remove duplicates
        identified_clauses.sort(key=lambda x: x['importance'], reverse=True)
        return identified_clauses[:20]  # Return top 20 most important clauses
    
    async def create_lease_document(
        self,
        file_path: str,
        document_type: DocumentType,
        extracted_text: str
    ) -> LeaseDocument:
        """Create a LeaseDocument object from processed content."""
        
        filename = os.path.basename(file_path)
        document_id = str(uuid.uuid4())
        
        # Extract structured information
        property_details = await self.extract_property_details(extracted_text)
        shared_ownership_details = await self.extract_shared_ownership_details(extracted_text)
        key_clauses = await self.identify_key_clauses(extracted_text)
        
        # Generate summary
        summary = await self._generate_document_summary(
            extracted_text, document_type, property_details
        )
        
        return LeaseDocument(
            id=document_id,
            document_type=document_type,
            filename=filename,
            upload_date=datetime.now(),
            processed_date=datetime.now(),
            property_details=property_details,
            shared_ownership_details=shared_ownership_details,
            key_clauses=key_clauses,
            summary=summary,
            chunk_ids=[]  # Will be populated by RAG service
        )
    
    # Helper methods for extraction (simplified implementations)
    
    def _extract_address(self, text: str) -> Optional[str]:
        """Extract property address from text."""
        # Look for common address patterns
        import re
        
        # Simple pattern for UK addresses
        address_pattern = r'(?:Property|Address|Premises)[\s:]*([A-Za-z0-9\s,]+(?:Road|Street|Avenue|Lane|Close|Drive|Way|Place|Square|Gardens)[A-Za-z0-9\s,]*[A-Z]{1,2}\d{1,2}\s?\d[A-Z]{2})'
        
        matches = re.finditer(address_pattern, text, re.IGNORECASE)
        for match in matches:
            return match.group(1).strip()
        
        return None
    
    def _extract_property_type(self, text: str) -> Optional[PropertyType]:
        """Extract property type from text."""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['flat', 'apartment']):
            return PropertyType.FLAT
        elif 'house' in text_lower:
            return PropertyType.HOUSE
        elif 'maisonette' in text_lower:
            return PropertyType.MAISONETTE
        elif 'bungalow' in text_lower:
            return PropertyType.BUNGALOW
        
        return None
    
    def _extract_tenure_type(self, text: str) -> Optional[TenureType]:
        """Extract tenure type from text."""
        text_lower = text.lower()
        
        if 'shared ownership' in text_lower or 'shared equity' in text_lower:
            return TenureType.SHARED_OWNERSHIP
        elif 'leasehold' in text_lower:
            return TenureType.LEASEHOLD
        elif 'commonhold' in text_lower:
            return TenureType.COMMONHOLD
        elif 'freehold' in text_lower:
            return TenureType.FREEHOLD
        
        return None
    
    def _extract_lease_start_date(self, text: str) -> Optional[date]:
        """Extract lease start date from text."""
        import re
        from datetime import datetime
        
        # Look for date patterns near "commencement" or "start"
        date_pattern = r'(\d{1,2})[\/\-\.](\d{1,2})[\/\-\.](\d{4})'
        
        # Find dates near relevant keywords
        keywords = ['commencement', 'start', 'beginning', 'granted']
        for keyword in keywords:
            keyword_pos = text.lower().find(keyword)
            if keyword_pos != -1:
                # Look for dates within 100 characters of the keyword
                search_text = text[max(0, keyword_pos - 50):keyword_pos + 100]
                matches = re.finditer(date_pattern, search_text)
                for match in matches:
                    try:
                        day, month, year = match.groups()
                        return date(int(year), int(month), int(day))
                    except ValueError:
                        continue
        
        return None
    
    def _extract_lease_end_date(self, text: str) -> Optional[date]:
        """Extract lease end date from text."""
        import re

        date_pattern = r'(\d{1,2})[\/\-\.](\d{1,2})[\/\-\.](\d{4})'
        keywords = ['expiry', 'expires', 'end', 'determination', 'termination']

        for keyword in keywords:
            keyword_pos = text.lower().find(keyword)
            if keyword_pos != -1:
                search_text = text[max(0, keyword_pos - 50):keyword_pos + 100]
                for match in re.finditer(date_pattern, search_text):
                    try:
                        day, month, year = match.groups()
                        return date(int(year), int(month), int(day))
                    except ValueError:
                        continue

        return None
    
    def _extract_ground_rent(self, text: str) -> Optional[Decimal]:
        """Extract ground rent amount from text."""
        import re
        from decimal import Decimal
        
        # Look for ground rent patterns
        patterns = [
            r'ground rent.*?£(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'£(\d+(?:,\d{3})*(?:\.\d{2})?).*?ground rent'
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                amount_str = match.group(1).replace(',', '')
                try:
                    return Decimal(amount_str)
                except:
                    continue
        
        return None
    
    def _extract_service_charge(self, text: str) -> Optional[Decimal]:
        """Extract service charge amount from text."""
        import re

        patterns = [
            r'service charge.*?£(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'£(\d+(?:,\d{3})*(?:\.\d{2})?).*?service charge',
            r'maintenance charge.*?£(\d+(?:,\d{3})*(?:\.\d{2})?)',
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                try:
                    return Decimal(match.group(1).replace(',', ''))
                except Exception:
                    continue

        return None
    
    def _extract_share_percentage(self, text: str) -> Optional[Decimal]:
        """Extract shared ownership percentage from text."""
        import re
        from decimal import Decimal
        
        # Look for percentage patterns
        patterns = [
            r'(\d+(?:\.\d+)?)%.*?share',
            r'share.*?(\d+(?:\.\d+)?)%',
            r'(\d+(?:\.\d+)?) per cent.*?share'
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    return Decimal(match.group(1))
                except:
                    continue
        
        return None
    
    def _extract_property_value(self, text: str) -> Optional[Decimal]:
        """Extract property value from text."""
        import re

        patterns = [
            r'(?:market value|open market value|property value|valuation|valued at).*?£(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'£(\d+(?:,\d{3})*(?:\.\d{2})?).*?(?:market value|open market value|valuation)',
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                try:
                    return Decimal(match.group(1).replace(',', ''))
                except Exception:
                    continue

        return None
    
    def _extract_monthly_rent(self, text: str) -> Optional[Decimal]:
        """Extract monthly rent amount from text."""
        import re

        patterns = [
            r'(?:monthly rent|rent per month|per month).*?£(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'£(\d+(?:,\d{3})*(?:\.\d{2})?).*?(?:per month|monthly rent|pcm)',
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                try:
                    return Decimal(match.group(1).replace(',', ''))
                except Exception:
                    continue

        return None
    
    def _check_staircasing_allowed(self, text: str) -> bool:
        """Check if staircasing is allowed."""
        staircasing_keywords = ['staircasing', 'additional shares', 'further acquisition']
        restriction_keywords = ['not permitted', 'prohibited', 'not allowed']
        
        text_lower = text.lower()
        
        has_staircasing = any(keyword in text_lower for keyword in staircasing_keywords)
        has_restrictions = any(keyword in text_lower for keyword in restriction_keywords)
        
        return has_staircasing and not has_restrictions
    
    def _extract_min_staircasing(self, text: str) -> Optional[Decimal]:
        """Extract minimum staircasing percentage."""
        import re

        patterns = [
            r'minimum.*?staircas(?:ing|e).*?(\d+(?:\.\d+)?)%',
            r'staircas(?:ing|e).*?minimum.*?(\d+(?:\.\d+)?)%',
            r'(\d+(?:\.\d+)?)%.*?minimum.*?staircas',
        ]

        for pattern in patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                try:
                    return Decimal(match.group(1))
                except Exception:
                    continue

        return None
    
    def _split_into_sections(self, text: str) -> List[str]:
        """Split document text into logical sections."""
        # Split by common section markers
        section_markers = [
            r'\n\d+\.',  # Numbered sections
            r'\n[A-Z]+\.',  # Lettered sections
            r'\nClause \d+',  # Clause sections
            r'\n\([a-z]\)',  # Sub-sections
        ]
        
        import re
        
        # Start with the full text as one section
        sections = [text]
        
        # Split by each marker type
        for marker in section_markers:
            new_sections = []
            for section in sections:
                splits = re.split(marker, section)
                new_sections.extend([s.strip() for s in splits if s.strip()])
            sections = new_sections
        
        # Filter out very short sections
        return [s for s in sections if len(s) > 100]
    
    def _assess_clause_importance(self, section: str, clause_type: str) -> float:
        """Assess the importance of a clause section."""
        importance_weights = {
            'repairs': 0.9,
            'service_charges': 0.8,
            'ground_rent': 0.7,
            'use_restrictions': 0.6,
            'staircasing': 0.9,
            'assignment': 0.5,
            'subletting': 0.4,
            'alterations': 0.3
        }
        
        base_importance = importance_weights.get(clause_type, 0.5)
        
        # Increase importance based on specific keywords
        high_importance_keywords = ['must', 'shall', 'required', 'obligation', 'covenant']
        keyword_bonus = sum(0.1 for keyword in high_importance_keywords if keyword.lower() in section.lower())
        
        return min(base_importance + keyword_bonus, 1.0)
    
    async def _generate_document_summary(
        self,
        text: str, 
        document_type: DocumentType,
        property_details: Optional[PropertyDetails]
    ) -> str:
        """Generate a summary of the document."""
        
        summary_parts = [f"Document Type: {document_type.value}"]
        
        if property_details:
            if property_details.address:
                summary_parts.append(f"Property: {property_details.address}")
            if property_details.tenure_type:
                summary_parts.append(f"Tenure: {property_details.tenure_type.value}")
        
        # Add key facts
        text_length = len(text)
        summary_parts.append(f"Document length: {text_length:,} characters")
        
        return " | ".join(summary_parts)