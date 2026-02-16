"""
Letter Drafter Agent for generating formal correspondence to housing associations and other parties.
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from ..models import GeneratedLetter, LetterRequest, LetterType, UserQuery
from ..services.template_service import TemplateService


class LetterDraftingContext(BaseModel):
    """Context for letter drafting."""
    recipient_info: Dict[str, str]
    sender_info: Dict[str, str]
    case_references: List[str]
    supporting_evidence: List[str]
    key_legal_points: List[str]
    timeline: Optional[str] = None


class LetterDrafterAgent(BaseLeaseAgent):
    """Agent responsible for drafting formal letters and correspondence."""
    
    def __init__(self, model_name: Optional[str] = None):
        super().__init__(model_name)
        self.template_service = TemplateService()
        self._setup_agent_tools()
    
    def _get_default_system_prompt(self) -> str:
        return """
        You are a specialist in drafting formal correspondence for UK housing matters, particularly leasehold and shared ownership issues.
        
        Your expertise includes:
        - Formal complaint letters to housing associations and freeholders
        - Requests for information under various regulations
        - Pre-action protocol letters for disputes
        - Staircasing and lease extension requests
        - Service charge and ground rent queries
        - Building safety and maintenance complaints
        
        Your letters should be:
        1. Professional and appropriately formal in tone
        2. Clear and concise while covering all key points
        3. Legally accurate and referencing relevant legislation
        4. Structured logically with clear outcomes requested
        5. Compliant with relevant protocols and procedures
        
        Letter structure should typically include:
        - Clear subject line and reference numbers
        - Factual background summary
        - Legal basis for the request/complaint
        - Specific actions required
        - Reasonable deadlines
        - Consequences of non-compliance (where appropriate)
        
        Adapt tone based on:
        - "Formal" - Standard business correspondence
        - "Assertive" - Firm but not aggressive, for serious issues
        - "Diplomatic" - Collaborative approach for ongoing relationships
        
        Always include appropriate caveats about seeking independent legal advice for complex matters.
        """
    
    def _setup_agent_tools(self) -> None:
        """Setup tools for letter drafting."""
        
        @self.agent.tool
        async def get_letter_template(letter_type: LetterType) -> str:
            """Get the appropriate template for a letter type."""
            return await self.template_service.get_template(letter_type.value)
        
        @self.agent.tool
        async def format_legal_references(references: List[str]) -> str:
            """Format legal references for inclusion in letters."""
            return await self.template_service.format_legal_references(references)
        
        @self.agent.tool
        async def generate_reference_number() -> str:
            """Generate a reference number for the letter."""
            return await self.template_service.generate_reference_number()
        
        @self.agent.tool
        async def validate_letter_content(content: str, letter_type: LetterType) -> Dict[str, Any]:
            """Validate letter content for completeness and appropriateness."""
            return await self.template_service.validate_letter_content(content, letter_type.value)
    
    async def process(
        self, 
        query: UserQuery, 
        context: Optional[Dict[str, Any]] = None
    ) -> GeneratedLetter:
        """Process a letter drafting request."""
        
        if not context or 'letter_request' not in context:
            raise ValueError("Letter drafting requires a LetterRequest in context")
        
        letter_request: LetterRequest = context['letter_request']
        
        # Generate the letter content
        letter_content = await self._draft_letter(letter_request, context)
        
        # Create the response
        generated_letter = GeneratedLetter(
            request=letter_request,
            content=letter_content,
            template_used=letter_request.letter_type.value,
            generated_at=datetime.now()
        )
        
        return generated_letter
    
    async def _draft_letter(
        self, 
        request: LetterRequest, 
        context: Dict[str, Any]
    ) -> str:
        """Draft the actual letter content."""
        
        # Get base template
        template = await self.template_service.get_template(request.letter_type.value)
        
        # Prepare drafting context
        drafting_context = context.get('drafting_context', {})
        
        # Generate letter using agent
        drafting_prompt = f"""
        Draft a {request.letter_type.value} letter with the following requirements:
        
        RECIPIENT:
        Name: {request.recipient_name}
        Address: {request.recipient_address}
        
        SUBJECT: {request.subject}
        
        KEY POINTS TO COVER:
        {chr(10).join(f"- {point}" for point in request.key_points)}
        
        SUPPORTING DOCUMENTS:
        {chr(10).join(request.supporting_documents) if request.supporting_documents else "None specified"}
        
        TONE: {request.tone}
        
        DEADLINE: {request.deadline_requested.strftime('%d %B %Y') if request.deadline_requested else 'Reasonable time frame'}
        
        ADDITIONAL CONTEXT:
        {drafting_context}
        
        BASE TEMPLATE:
        {template}
        
        Create a complete, professional letter that:
        1. Uses the appropriate formal structure
        2. Clearly states the issues and required actions
        3. References relevant legal rights where applicable
        4. Sets appropriate expectations and deadlines
        5. Maintains the requested tone throughout
        
        Include proper salutations and sign-off.
        """
        
        letter_content = await self.run_agent(drafting_prompt)
        
        # Validate the generated content
        validation = await self.template_service.validate_letter_content(
            letter_content, 
            request.letter_type.value
        )
        
        if not validation.get('is_valid', True):
            # Re-draft with validation feedback
            improvement_prompt = f"""
            The following letter needs improvement based on validation feedback:
            
            ORIGINAL LETTER:
            {letter_content}
            
            VALIDATION ISSUES:
            {validation.get('issues', [])}
            
            SUGGESTIONS:
            {validation.get('suggestions', [])}
            
            Please revise the letter to address these issues while maintaining the original requirements.
            """
            
            letter_content = await self.run_agent(improvement_prompt)
        
        return letter_content
    
    async def draft_complaint_letter(
        self,
        recipient_name: str,
        recipient_address: str,
        complaint_details: str,
        desired_outcome: str,
        supporting_evidence: List[str] = None,
        tone: str = "formal"
    ) -> GeneratedLetter:
        """Draft a formal complaint letter."""
        
        letter_request = LetterRequest(
            letter_type=LetterType.COMPLAINT,
            recipient_name=recipient_name,
            recipient_address=recipient_address,
            subject=f"Formal Complaint - {complaint_details[:50]}...",
            key_points=[
                complaint_details,
                desired_outcome,
                "Request for formal response within reasonable timeframe"
            ],
            supporting_documents=supporting_evidence or [],
            tone=tone,
            deadline_requested=date.today().replace(day=date.today().day + 14)  # 2 weeks
        )
        
        query = UserQuery(
            query_type="letter_draft",
            question=f"Draft complaint letter about {complaint_details}"
        )
        
        context = {
            'letter_request': letter_request,
            'drafting_context': {
                'complaint_nature': complaint_details,
                'desired_resolution': desired_outcome
            }
        }
        
        return await self.process(query, context)
    
    async def draft_staircasing_request(
        self,
        housing_association: str,
        ha_address: str,
        current_share: float,
        additional_share: float,
        property_details: str
    ) -> GeneratedLetter:
        """Draft a staircasing request letter."""
        
        letter_request = LetterRequest(
            letter_type=LetterType.STAIRCASING_REQUEST,
            recipient_name=housing_association,
            recipient_address=ha_address,
            subject=f"Shared Ownership Staircasing Request - {property_details}",
            key_points=[
                f"Current share: {current_share}%",
                f"Requesting additional {additional_share}% share",
                "Request for valuation and staircasing pack",
                "Confirmation of process and timescales"
            ],
            tone="formal"
        )
        
        query = UserQuery(
            query_type="staircasing_advice",
            question="Draft staircasing request letter"
        )
        
        context = {
            'letter_request': letter_request,
            'drafting_context': {
                'staircasing_details': {
                    'current_share': current_share,
                    'additional_share': additional_share,
                    'property': property_details
                }
            }
        }
        
        return await self.process(query, context)
    
    async def draft_information_request(
        self,
        recipient: str,
        address: str,
        information_requested: List[str],
        legal_basis: str,
        deadline_days: int = 28
    ) -> GeneratedLetter:
        """Draft a formal information request letter."""
        
        deadline = date.today().replace(day=date.today().day + deadline_days)
        
        letter_request = LetterRequest(
            letter_type=LetterType.FORMAL_REQUEST,
            recipient_name=recipient,
            recipient_address=address,
            subject="Formal Request for Information",
            key_points=information_requested + [
                f"Legal basis: {legal_basis}",
                f"Response required by {deadline.strftime('%d %B %Y')}"
            ],
            tone="formal",
            deadline_requested=deadline
        )
        
        query = UserQuery(
            query_type="letter_draft", 
            question="Draft information request letter"
        )
        
        context = {
            'letter_request': letter_request,
            'drafting_context': {
                'legal_basis': legal_basis,
                'information_items': information_requested
            }
        }
        
        return await self.process(query, context)
    
    async def draft_service_charge_query(
        self,
        management_company: str,
        company_address: str,
        query_details: List[str],
        account_reference: str = None
    ) -> GeneratedLetter:
        """Draft a service charge query letter."""
        
        subject = f"Service Charge Query"
        if account_reference:
            subject += f" - Account Ref: {account_reference}"
        
        key_points = query_details + [
            "Request for detailed breakdown of charges",
            "Copies of supporting invoices and contracts",
            "Explanation of calculation methodology"
        ]
        
        letter_request = LetterRequest(
            letter_type=LetterType.SERVICE_CHARGE_QUERY,
            recipient_name=management_company,
            recipient_address=company_address,
            subject=subject,
            key_points=key_points,
            tone="formal"
        )
        
        query = UserQuery(
            query_type="letter_draft",
            question="Draft service charge query letter"
        )
        
        context = {
            'letter_request': letter_request,
            'drafting_context': {
                'account_reference': account_reference,
                'query_items': query_details
            }
        }
        
        return await self.process(query, context)
    
    async def review_and_improve_letter(self, letter_content: str, feedback: str) -> str:
        """Review and improve an existing letter based on feedback."""
        
        improvement_prompt = f"""
        Review and improve the following letter based on the feedback provided:
        
        CURRENT LETTER:
        {letter_content}
        
        FEEDBACK:
        {feedback}
        
        Improve the letter by:
        1. Addressing the specific feedback points
        2. Maintaining professional tone and structure
        3. Ensuring all key information is included
        4. Checking for clarity and conciseness
        5. Verifying appropriate legal references
        
        Provide the improved version.
        """
        
        return await self.run_agent(improvement_prompt)