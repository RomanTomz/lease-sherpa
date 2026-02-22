"""
Main orchestrator for coordinating Lease Sherpa agents and services.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from loguru import logger

from ..agents.advisory import AdvisoryAgent
from ..agents.document_analyzer import DocumentAnalyzerAgent, DocumentAnalysisResult
from ..agents.legislation_researcher import LegislationResearcherAgent
from ..agents.letter_drafter import LetterDrafterAgent
from ..agents.staircasing_advisor import StaircasingAdvisorAgent
from .config import settings
from ..models import (
    AdvisoryResponse,
    DocumentType,
    GeneratedLetter,
    LetterRequest,
    QueryType,
    StaircasingAdvice,
    UserQuery,
    Case,
    CaseStatus,
    CitedAdvisoryResponse,
    LegalCitation
)
from ..services.rag_service import RAGService
from ..services.document_processor import DocumentProcessor
from ..services.legislation_service import LegislationService
from ..services.template_service import TemplateService
from ..services.valuation_service import ValuationService


class LeaseAdvisorOrchestrator:
    """
    Main orchestrator that coordinates all Lease Sherpa agents and provides
    a unified interface for the application.
    Uses dependency injection to avoid expensive agent duplication.
    \"""
    
    def __init__(self):
        # Initialize shared services once
        self.rag_service = RAGService()
        self.doc_processor = DocumentProcessor()
        self.legislation_service = LegislationService()
        self.template_service = TemplateService()
        self.valuation_service = ValuationService()
        
        # Initialize agents with shared services (avoiding duplication)
        self.document_analyzer = DocumentAnalyzerAgent(
            rag_service=self.rag_service,
            doc_processor=self.doc_processor
        )
        self.legislation_researcher = LegislationResearcherAgent(
            legislation_service=self.legislation_service
        )
        # Advisory agent gets access to other agents' services, not the agents themselves
        self.advisory_agent = AdvisoryAgent(
            rag_service=self.rag_service,
            legislation_service=self.legislation_service
        )
        self.letter_drafter = LetterDrafterAgent(
            template_service=self.template_service
        )
        self.staircasing_advisor = StaircasingAdvisorAgent(
            valuation_service=self.valuation_service
        )
        
        # Case management
        self.active_cases: Dict[str, Case] = {}
        
        logger.info("Lease Advisor Orchestrator initialized with shared services")
    
    async def process_user_query(
        self, 
        query: UserQuery,
        context: Optional[Dict[str, Any]] = None
    ) -> Union[AdvisoryResponse, DocumentAnalysisResult, GeneratedLetter, StaircasingAdvice]:
        """
        Process a user query by routing it to the appropriate agent(s).
        """
        logger.info(f"Processing {query.query_type} query: {query.question[:100]}...")
        
        try:
            if query.query_type == QueryType.GENERAL_ADVICE:
                return await self.advisory_agent.process(query, context)
                
            elif query.query_type == QueryType.LEGISLATION_LOOKUP:
                return await self.legislation_researcher.process(query, context)
                
            elif query.query_type == QueryType.LETTER_DRAFT:
                return await self.letter_drafter.process(query, context)
                
            elif query.query_type == QueryType.STAIRCASING_ADVICE:
                return await self.staircasing_advisor.process(query, context)
                
            elif query.query_type == QueryType.DISPUTE_RESOLUTION:
                # For disputes, we need both advisory and legislation research
                return await self._handle_dispute_query(query, context)
                
            else:
                raise ValueError(f"Unsupported query type: {query.query_type}")
                
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            raise
    
    async def analyze_document(
        self, 
        file_path: str, 
        document_type: DocumentType
    ) -> DocumentAnalysisResult:
        """Analyze a lease or related document."""
        logger.info(f"Analyzing {document_type.value} document: {file_path}")
        
        return await self.document_analyzer.analyze_document(file_path, document_type)
    
    async def get_comprehensive_advice(
        self,
        question: str,
        document_ids: List[str] = None,
        urgency: str = "normal"
    ) -> Dict[str, Any]:
        """
        Get comprehensive advice that combines multiple agent capabilities.
        """
        logger.info(f"Getting comprehensive advice for: {question[:100]}...")
        
        query = UserQuery(
            query_type=QueryType.GENERAL_ADVICE,
            question=question,
            document_ids=document_ids or [],
            urgency=urgency
        )
        
        context = {'document_ids': document_ids or []}
        
        # Run advisory and legislation research in parallel
        advisory_task = asyncio.create_task(
            self.advisory_agent.process(query, context)
        )
        legislation_task = asyncio.create_task(
            self.legislation_researcher.process(query, context)
        )
        
        advisory_response, legislation_analysis = await asyncio.gather(
            advisory_task, legislation_task
        )
        
        return {
            'primary_advice': advisory_response,
            'legislation_analysis': legislation_analysis,
            'confidence_score': advisory_response.confidence_score,
            'urgency_level': urgency
        }
    
    async def draft_letter_with_context(
        self,
        letter_request: LetterRequest,
        relevant_documents: List[str] = None
    ) -> GeneratedLetter:
        """Draft a letter with supporting context from user's documents."""
        
        # Gather relevant context from documents
        context = {'letter_request': letter_request}
        
        if relevant_documents:
            # Get relevant information from documents to support the letter
            document_context = await self._gather_document_context_for_letter(
                letter_request, relevant_documents
            )
            context['drafting_context'] = document_context
        
        query = UserQuery(
            query_type=QueryType.LETTER_DRAFT,
            question=f"Draft {letter_request.letter_type.value} letter: {letter_request.subject}"
        )
        
        return await self.letter_drafter.process(query, context)
    
    async def get_staircasing_strategy(
        self,
        property_details: Dict[str, Any],
        financial_info: Dict[str, Any],
        scenarios: List[float] = None
    ) -> Dict[str, Any]:
        """Get comprehensive staircasing strategy advice."""
        
        if not scenarios:
            scenarios = [10.0, 25.0, 50.0]  # Default scenarios
        
        # This would need the SharedOwnershipDetails model populated
        # Implementation would extract from property_details
        
        query = UserQuery(
            query_type=QueryType.STAIRCASING_ADVICE,
            question="Provide comprehensive staircasing strategy"
        )
        
        # Would need to construct proper context with SharedOwnershipDetails
        context = {
            'shared_ownership_details': None,  # Would populate from property_details
            'financial_info': financial_info,
            'scenarios': scenarios
        }
        
        return await self.staircasing_advisor.process(query, context)
    
    async def _handle_dispute_query(
        self, 
        query: UserQuery, 
        context: Optional[Dict[str, Any]]
    ) -> AdvisoryResponse:
        """Handle dispute resolution queries with enhanced analysis."""
        
        # Get comprehensive advisory response
        advisory_response = await self.advisory_agent.process(query, context)
        
        # Enhance with position strength evaluation
        if context and context.get('document_ids'):
            position_evaluation = await self.advisory_agent.evaluate_position_strength(
                query.question,
                context['document_ids']
            )
            
            # Combine the responses
            advisory_response.response += f"\n\nPosition Strength Analysis:\n{position_evaluation['evaluation']}"
            advisory_response.recommended_actions.extend([
                "Consider strength of position before proceeding",
                "Gather supporting evidence",
                "Consider alternative dispute resolution"
            ])
        
        return advisory_response
    
    async def _gather_document_context_for_letter(
        self,
        letter_request: LetterRequest,
        document_ids: List[str]
    ) -> Dict[str, Any]:
        """Gather relevant context from documents to support letter drafting."""
        
        # This would extract relevant clauses and information
        # from the user's documents that support the letter's purpose
        
        context = {
            'relevant_clauses': [],
            'key_dates': [],
            'financial_obligations': [],
            'supporting_evidence': []
        }
        
        # Implementation would use RAG service to find relevant information
        # based on the letter type and subject
        
        return context
    
    async def get_quick_answer(self, question: str) -> str:
        """Get a quick answer for simple questions."""
        return await self.advisory_agent.get_quick_advice(question)
    
    async def compare_lease_documents(self, document_ids: List[str]) -> str:
        """Compare multiple lease documents."""
        if len(document_ids) < 2:
            raise ValueError("Need at least 2 documents to compare")
        
        return await self.document_analyzer.compare_documents(document_ids)
    
    async def get_legislation_updates(self, topic: str) -> str:
        """Get recent updates on specific housing legislation."""
        return await self.legislation_researcher.get_legislation_updates(topic)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check the health of all agents and services."""
        health_status = {
            'orchestrator': 'healthy',
            'agents': {},
            'services': {},
            'configuration': {
                'model': settings.model_name,
                'debug_mode': settings.debug
            }
        }
        
        # Check each agent
        agents = {
            'document_analyzer': self.document_analyzer,
            'legislation_researcher': self.legislation_researcher,
            'advisory_agent': self.advisory_agent,
            'letter_drafter': self.letter_drafter,
            'staircasing_advisor': self.staircasing_advisor
        }
        
        for name, agent in agents.items():
            try:
                # Basic health check - can initialize agent
                _ = agent.agent
                health_status['agents'][name] = 'healthy'
            except Exception as e:
                health_status['agents'][name] = f'error: {str(e)}'
        
        return health_status
    
    async def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics and usage information."""
        return {
            'agents_initialized': len([
                self.document_analyzer,
                self.legislation_researcher, 
                self.advisory_agent,
                self.letter_drafter,
                self.staircasing_advisor
            ]),
            'configuration': {
                'model_name': settings.model_name,
                'vector_db_path': settings.vector_db_path,
                'chunk_size': settings.chunk_size,
                'log_level': settings.log_level
            },
            'version': settings.version
        }
    
    # Enhanced methods for citation and case management
    
    async def process_query_with_citations(
        self, 
        query: UserQuery,
        context: Optional[Dict[str, Any]] = None
    ) -> CitedAdvisoryResponse:
        """Process query and return response with proper citations."""
        
        # Validate API key before processing  
        settings.validate_for_ai_operations()
        
        logger.info(f"Processing cited query: {query.question[:100]}...")
        
        try:
            # Use legislation researcher to get proper citations
            legislation_context = await self.legislation_researcher.research_with_citations(
                query.question
            )
            
            # Get document context if available
            document_context = ""
            if query.document_ids:
                doc_results = await self.rag_service.search_similar(query.question, limit=5)
                document_context = "\n".join([doc.get('content', '') for doc in doc_results])
            
            # Generate response with citations
            response = await self.advisory_agent.process_with_citations(
                query, 
                legislation_context.get('citations', []),
                document_context
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing cited query: {str(e)}")
            return CitedAdvisoryResponse(
                advice=f"I encountered an error: {str(e)}",
                confidence_level="low",
                limitations=["Technical error occurred", "Unable to access research capabilities"],
                recommended_actions=["Try rephrasing your question", "Contact support if issue persists"]
            )
    
    # Case Management Methods
    
    async def create_case(
        self,
        title: str,
        issue_type: str,
        property_address: str,
        issue_description: str,
        outcome_sought: str
    ) -> Case:
        """Create a new case for tracking housing issues."""
        from ..models import CaseIssueType, CaseStatus
        
        case = Case(
            title=title,
            issue_type=CaseIssueType(issue_type),
            status=CaseStatus.INITIAL_ASSESSMENT,
            property_address=property_address,
            issue_description=issue_description,
            outcome_sought=outcome_sought
        )
        
        self.active_cases[case.case_id] = case
        logger.info(f"Created new case: {case.case_id}")
        return case

    async def get_case(self, case_id: str) -> Optional[Case]:
        """Retrieve a case by ID."""
        return self.active_cases.get(case_id)

    async def list_active_cases(self) -> List[Case]:
        """List all active cases."""
        return list(self.active_cases.values())

    async def update_case_status(self, case_id: str, new_status: str) -> bool:
        """Update case status."""
        from ..models import CaseStatus
        if case_id in self.active_cases:
            self.active_cases[case_id].status = CaseStatus(new_status)
            self.active_cases[case_id].updated_at = datetime.now()
            return True
        return False

    async def get_case_timeline(self, case_id: str) -> List[Dict[str, Any]]:
        """Get chronological timeline of case events."""
        case = self.active_cases.get(case_id)
        if not case:
            return []
        
        timeline = []
        
        # Add case creation  
        timeline.append({
            "date": case.created_at,
            "type": "case_created",
            "description": f"Case '{case.title}' created"
        })
        
        # Add actions
        for action in case.actions_taken:
            timeline.append({
                "date": datetime.combine(action.date_taken, datetime.min.time()).replace(tzinfo=None),
                "type": "action",
                "description": action.title,
                "details": action.description
            })
        
        # Sort by date
        timeline.sort(key=lambda x: x["date"])
        return timeline
    
    async def shutdown(self):
        """Cleanup resources when shutting down."""
        logger.info("Shutting down Lease Advisor Orchestrator")
        # Any cleanup logic would go here