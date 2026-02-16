"""
Template service for managing letter templates and document generation.
"""

import os
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List

import jinja2
from loguru import logger

from ..core.config import settings
from ..models import LetterType


class TemplateService:
    """Service for managing letter templates and document generation."""
    
    def __init__(self):
        self.template_path = Path(settings.letter_templates_path)
        self.template_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize Jinja2 environment
        self.jinja_env = jinja2.Environment(
            loader=jinja2.FileSystemLoader(str(self.template_path)),
            autoescape=jinja2.select_autoescape(['html', 'xml'])
        )
        
        # Initialize default templates
        self._create_default_templates()
        
        logger.info("TemplateService initialized")
    
    async def get_template(self, letter_type: str) -> str:
        """Get template content for a specific letter type."""
        
        template_file = f"{letter_type}.txt"
        template_path = self.template_path / template_file
        
        if template_path.exists():
            with open(template_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            # Return a basic template if specific one doesn't exist
            return self._get_basic_template(letter_type)
    
    async def render_template(
        self,
        letter_type: str,
        context: Dict[str, Any]
    ) -> str:
        """Render a letter template with the given context."""
        
        try:
            template = self.jinja_env.get_template(f"{letter_type}.txt")
            return template.render(**context)
        except jinja2.TemplateNotFound:
            # Fall back to basic template
            basic_template = self._get_basic_template(letter_type)
            template = jinja2.Template(basic_template)
            return template.render(**context)
    
    async def format_legal_references(self, references: List[str]) -> str:
        """Format legal references for inclusion in letters."""
        
        if not references:
            return ""
        
        formatted_refs = []
        for ref in references:
            # Clean and format each reference
            formatted_ref = ref.strip()
            if not formatted_ref.startswith(('Section', 'Act', 'Regulation')):
                formatted_ref = f"Section {formatted_ref}"
            formatted_refs.append(formatted_ref)
        
        if len(formatted_refs) == 1:
            return formatted_refs[0]
        elif len(formatted_refs) == 2:
            return f"{formatted_refs[0]} and {formatted_refs[1]}"
        else:
            return ", ".join(formatted_refs[:-1]) + f", and {formatted_refs[-1]}"
    
    async def generate_reference_number(self) -> str:
        """Generate a reference number for letters."""
        
        today = date.today()
        timestamp = datetime.now().strftime("%H%M%S")
        
        return f"LS-{today.strftime('%Y%m%d')}-{timestamp}"
    
    async def validate_letter_content(
        self, 
        content: str, 
        letter_type: str
    ) -> Dict[str, Any]:
        """Validate letter content for completeness and appropriateness."""
        
        validation_result = {
            'is_valid': True,
            'issues': [],
            'suggestions': []
        }
        
        # Basic validation rules
        required_elements = {
            'complaint': ['recipient', 'subject', 'issue description', 'desired outcome'],
            'formal_request': ['recipient', 'request details', 'legal basis', 'deadline'],
            'staircasing_request': ['current share', 'additional share', 'valuation request'],
            'service_charge_query': ['account details', 'specific charges questioned', 'supporting evidence request']
        }
        
        if letter_type in required_elements:
            elements = required_elements[letter_type]
            
            for element in elements:
                if not self._check_element_present(content, element):
                    validation_result['issues'].append(f"Missing {element}")
                    validation_result['is_valid'] = False
        
        # Check for appropriate tone and formality
        if self._check_inappropriate_language(content):
            validation_result['issues'].append("Inappropriate language detected")
            validation_result['suggestions'].append("Use more formal, professional language")
        
        # Check for essential formal elements
        if 'Yours sincerely' not in content and 'Yours faithfully' not in content:
            validation_result['suggestions'].append("Include appropriate closing (Yours sincerely/faithfully)")
        
        if not any(word in content.lower() for word in ['dear', 'to whom it may concern']):
            validation_result['suggestions'].append("Include proper salutation")
        
        return validation_result
    
    def _create_default_templates(self):
        """Create default letter templates if they don't exist."""
        
        templates = {
            'complaint': """
[Your Name]
[Your Address]
[Date]

[Recipient Name]
[Recipient Address]

Dear [Recipient],

Re: {{ subject }}

I am writing to formally complain about {{ issue_description }}.

{{ complaint_details }}

Under {{ legal_basis }}, I believe that {{ your_position }}.

I would like {{ desired_outcome }} by {{ deadline }}.

I look forward to your prompt response within 14 days of receipt of this letter.

Yours sincerely,

[Your Name]
            """.strip(),
            
            'formal_request': """
[Your Name]
[Your Address]
[Date]

[Recipient Name]
[Recipient Address]

Dear [Recipient],

Re: {{ subject }}

I am writing to formally request {{ request_details }}.

{{ legal_basis }}

{{ supporting_information }}

Please provide the requested information by {{ deadline }}.

I look forward to hearing from you.

Yours sincerely,

[Your Name]
            """.strip(),
            
            'staircasing_request': """
[Your Name]
[Your Address]
[Date]

[Housing Association Name]
[Housing Association Address]

Dear Sir/Madam,

Re: Shared Ownership Staircasing Request - {{ property_address }}

I am writing to formally request to staircase my shared ownership property.

Current Details:
- Current share owned: {{ current_share }}%
- Additional share requested: {{ additional_share }}%
- Property address: {{ property_address }}

I would like to request:
1. A current market valuation of the property
2. A staircasing pack with all necessary forms
3. Details of the process and expected timescales
4. Confirmation of all costs involved

Please confirm receipt of this request and provide the valuation arrangements.

Yours faithfully,

[Your Name]
            """.strip(),
            
            'service_charge_query': """
[Your Name]
[Your Address]
[Date]

[Management Company Name]
[Management Company Address]

Dear Sir/Madam,

Re: Service Charge Query - Account Reference: {{ account_reference }}

I am writing regarding my service charge account for {{ property_address }}.

I have queries about the following charges:
{{ charge_queries }}

Under Section 21 of the Landlord and Tenant Act 1985, I request:
1. A detailed breakdown of all charges
2. Copies of invoices and supporting documentation
3. Evidence of consultation where required under Section 20

Please provide this information within 21 days.

Yours faithfully,

[Your Name]
            """.strip()
        }
        
        for template_name, content in templates.items():
            template_file = self.template_path / f"{template_name}.txt"
            if not template_file.exists():
                with open(template_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                logger.info(f"Created default template: {template_name}")
    
    def _get_basic_template(self, letter_type: str) -> str:
        """Get a basic template if specific one doesn't exist."""
        
        return """
[Your Name]
[Your Address]
[Date]

[Recipient Name]
[Recipient Address]

Dear [Recipient],

Re: {{ subject }}

{{ content }}

I look forward to your response.

Yours sincerely,

[Your Name]
        """.strip()
    
    def _check_element_present(self, content: str, element: str) -> bool:
        """Check if a required element is present in the letter content."""
        
        element_keywords = {
            'recipient': ['dear', 'to whom'],
            'subject': ['re:', 'subject:', 'regarding'],
            'issue description': ['complaint', 'issue', 'problem', 'matter'],
            'desired outcome': ['request', 'require', 'expect', 'want'],
            'legal basis': ['under', 'according to', 'pursuant to', 'section'],
            'deadline': ['by', 'within', 'before', 'deadline'],
            'current share': ['%', 'percent', 'share'],
            'additional share': ['additional', 'further', 'more'],
            'valuation request': ['valuation', 'value', 'assessment'],
            'account details': ['account', 'reference', 'property'],
            'specific charges': ['charge', 'cost', 'fee', '£'],
            'supporting evidence': ['invoice', 'receipt', 'documentation', 'evidence']
        }
        
        keywords = element_keywords.get(element, [element.lower()])
        content_lower = content.lower()
        
        return any(keyword in content_lower for keyword in keywords)
    
    def _check_inappropriate_language(self, content: str) -> bool:
        """Check for inappropriate language in the letter."""
        
        inappropriate_words = [
            'angry', 'furious', 'disgusting', 'terrible', 'awful',
            'stupid', 'ridiculous', 'pathetic', 'useless', 'incompetent'
        ]
        
        content_lower = content.lower()
        return any(word in content_lower for word in inappropriate_words)
    
    async def create_custom_template(
        self,
        template_name: str,
        template_content: str
    ) -> None:
        """Create a custom template."""
        
        template_file = self.template_path / f"{template_name}.txt"
        
        with open(template_file, 'w', encoding='utf-8') as f:
            f.write(template_content)
        
        logger.info(f"Created custom template: {template_name}")
    
    async def list_available_templates(self) -> List[str]:
        """List all available templates."""
        
        templates = []
        for file in self.template_path.glob("*.txt"):
            templates.append(file.stem)
        
        return sorted(templates)