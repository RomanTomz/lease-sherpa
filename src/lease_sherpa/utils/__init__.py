"""
Utility functions for Lease Sherpa.
"""

import re
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from loguru import logger


def extract_uk_postcode(text: str) -> Optional[str]:
    """Extract UK postcode from text."""
    
    # UK postcode regex pattern
    postcode_pattern = r'\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b'
    
    matches = re.finditer(postcode_pattern, text.upper())
    for match in matches:
        return match.group().replace(' ', '')  # Remove spaces
    
    return None


def format_currency(amount: float, include_pence: bool = True) -> str:
    """Format amount as UK currency."""
    
    if include_pence or amount != int(amount):
        return f"£{amount:,.2f}"
    else:
        return f"£{int(amount):,}"


def parse_uk_date(date_str: str) -> Optional[date]:
    """Parse various UK date formats."""
    
    # Common UK date formats
    date_formats = [
        "%d/%m/%Y",
        "%d-%m-%Y", 
        "%d %m %Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d %B %Y",
        "%d %b %Y",
        "%B %d, %Y",
        "%d st %B %Y",
        "%d nd %B %Y", 
        "%d rd %B %Y",
        "%d th %B %Y"
    ]
    
    # Clean the input
    cleaned_date = re.sub(r'\s+', ' ', date_str.strip())
    
    for fmt in date_formats:
        try:
            return datetime.strptime(cleaned_date, fmt).date()
        except ValueError:
            continue
    
    return None


def extract_percentage(text: str) -> Optional[float]:
    """Extract percentage value from text."""
    
    # Look for percentage patterns
    patterns = [
        r'(\d+(?:\.\d+)?)\s*%',
        r'(\d+(?:\.\d+)?)\s*per\s*cent',
        r'(\d+(?:\.\d+)?)\s*percent'
    ]
    
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                return float(match.group(1))
            except ValueError:
                continue
    
    return None


def extract_currency_amount(text: str) -> Optional[float]:
    """Extract currency amount from text."""
    
    # Look for currency patterns
    patterns = [
        r'£(\d+(?:,\d{3})*(?:\.\d{2})?)',
        r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*pounds?',
        r'GBP\s*(\d+(?:,\d{3})*(?:\.\d{2})?)'
    ]
    
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                amount_str = match.group(1).replace(',', '')
                return float(amount_str)
            except ValueError:
                continue
    
    return None


def clean_text(text: str) -> str:
    """Clean and normalize text for processing."""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove common document artifacts
    artifacts = [
        r'\[PAGE \d+\]',
        r'\[SIGNATURE PAGE\]',
        r'\[SEAL\]',
        r'---+',
        r'===+'
    ]
    
    for artifact in artifacts:
        text = re.sub(artifact, '', text, flags=re.IGNORECASE)
    
    return text.strip()


def validate_email(email: str) -> bool:
    """Validate email address format."""
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_uk_phone(phone: str) -> bool:
    """Validate UK phone number format."""
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # UK phone number patterns
    if digits_only.startswith('44'):
        # International format
        return len(digits_only) == 13
    elif digits_only.startswith('0'):
        # National format
        return len(digits_only) == 11
    else:
        # Local format (assuming 0 was omitted)
        return len(digits_only) == 10


def chunk_text(
    text: str, 
    chunk_size: int = 1000, 
    overlap: int = 200,
    respect_sentences: bool = True
) -> List[str]:
    """Split text into chunks with optional sentence boundary respect."""
    
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        if end >= len(text):
            # Last chunk
            chunks.append(text[start:])
            break
        
        if respect_sentences:
            # Try to end at sentence boundary
            sentence_end = text.rfind('.', start, end)
            if sentence_end > start + chunk_size // 2:  # Don't make chunks too small
                end = sentence_end + 1
        
        chunks.append(text[start:end])
        start = end - overlap  # Overlap chunks
    
    return [chunk.strip() for chunk in chunks if chunk.strip()]


def extract_clause_numbers(text: str) -> List[str]:
    """Extract clause numbers from legal text."""
    
    patterns = [
        r'(?:Clause|Section|Part)\s+(\d+(?:\.\d+)*)',
        r'(?:^|\s)(\d+(?:\.\d+)+)',  # Numbered subsections
        r'\(([a-z]+)\)',  # Lettered subsections
        r'\(([ivxlcdm]+)\)'  # Roman numeral subsections
    ]
    
    clause_numbers = []
    
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE)
        for match in matches:
            clause_numbers.append(match.group(1))
    
    return list(set(clause_numbers))  # Remove duplicates


def calculate_lease_remaining(
    start_date: date, 
    lease_length_years: int
) -> Dict[str, Any]:
    """Calculate remaining lease term."""
    
    end_date = date(
        start_date.year + lease_length_years,
        start_date.month,
        start_date.day
    )
    
    today = date.today()
    
    if today > end_date:
        return {
            'expired': True,
            'years_remaining': 0,
            'end_date': end_date,
            'total_years': lease_length_years
        }
    
    years_remaining = (end_date - today).days / 365.25
    
    return {
        'expired': False,
        'years_remaining': round(years_remaining, 1),
        'end_date': end_date,
        'total_years': lease_length_years,
        'marriageable': years_remaining > 80,  # Generally considered marriageable
        'needs_extension': years_remaining < 80
    }


def format_legal_reference(
    act_name: str,
    section: Optional[str] = None,
    subsection: Optional[str] = None
) -> str:
    """Format a legal reference consistently."""
    
    reference = act_name
    
    if section:
        reference += f", Section {section}"
    
    if subsection:
        reference += f"({subsection})"
    
    return reference


def anonymize_address(address: str) -> str:
    """Anonymize address for privacy while keeping structure."""
    
    # Replace house numbers with [NUMBER]
    address = re.sub(r'\d+[a-z]?(?=\s)', '[NUMBER]', address)
    
    # Replace postcodes with [POSTCODE]
    postcode_pattern = r'\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b'
    address = re.sub(postcode_pattern, '[POSTCODE]', address)
    
    return address


def extract_key_terms(text: str, domain: str = 'housing') -> List[str]:
    """Extract key terms relevant to the specified domain."""
    
    domain_terms = {
        'housing': [
            'leasehold', 'freehold', 'shared ownership', 'service charge',
            'ground rent', 'staircasing', 'lease extension', 'enfranchisement',
            'right to manage', 'commonhold', 'housing association', 'freeholder',
            'leaseholder', 'management company', 'major works', 'consultation',
            'tribunal', 'section 20', 'section 166', 'forfeiture', 'breach'
        ],
        'legal': [
            'covenant', 'demise', 'hereditaments', 'assignment', 'subletting',
            'mortgagee', 'charge', 'easement', 'restrictive covenant',
            'positive covenant', 'alienation', 'determination', 'surrender'
        ]
    }
    
    relevant_terms = domain_terms.get(domain, [])
    text_lower = text.lower()
    
    found_terms = []
    for term in relevant_terms:
        if term in text_lower:
            found_terms.append(term)
    
    return found_terms


def generate_summary_stats(data: List[Dict[str, Any]], fields: List[str]) -> Dict[str, Any]:
    """Generate summary statistics for numerical fields."""
    
    stats = {}
    
    for field in fields:
        values = []
        for item in data:
            if field in item and item[field] is not None:
                try:
                    values.append(float(item[field]))
                except (ValueError, TypeError):
                    continue
        
        if values:
            stats[field] = {
                'count': len(values),
                'min': min(values),
                'max': max(values),
                'mean': sum(values) / len(values),
                'median': sorted(values)[len(values) // 2]
            }
        else:
            stats[field] = {
                'count': 0,
                'min': None,
                'max': None,
                'mean': None,
                'median': None
            }
    
    return stats