"""
Main orchestrator for coordinating Lease Sherpa agents and services.
"""

import asyncio
from datetime import datetime, timezone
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
    """
    
    def __init__(self):
        # Initialize shared services once
        self.rag_service = RAGService()
        self.doc_processor = DocumentProcessor()
        self.legislation_service = LegislationService()
        self.template_service = TemplateService()
        self.valuation_service = ValuationService()
        
        # Initialize agents with shared services (dependency injection)
        self.document_analyzer = DocumentAnalyzerAgent(
            document_processor=self.doc_processor,
            rag_service=self.rag_service,
        )
        self.legislation_researcher = LegislationResearcherAgent(
            legislation_service=self.legislation_service,
        )
        self.advisory_agent = AdvisoryAgent(
            document_analyzer=self.document_analyzer,
            legislation_researcher=self.legislation_researcher,
            rag_service=self.rag_service,
        )
        self.letter_drafter = LetterDrafterAgent(template_service=self.template_service)
        self.staircasing_advisor = StaircasingAdvisorAgent(valuation_service=self.valuation_service)
        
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
        """
        Analyze a document (lease, service charge bill, etc.) and extract key information.
        """
        logger.info(f"Analyzing document: {file_path} as {document_type.value}")
        
        try:
            # Use the document analyzer agent
            result = await self.document_analyzer.analyze_document(file_path, document_type)
            
            logger.info(f"Document analysis completed for {file_path}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing document {file_path}: {str(e)}")
            raise

    async def quick_answer(self, question: str) -> str:
        """
        Get a quick answer to a simple question without full query processing.
        """
        logger.info(f"Processing quick question: {question[:100]}...")
        
        try:
            # Create a simple advisory query
            query = UserQuery(
                query_type=QueryType.GENERAL_ADVICE,
                question=question
            )
            
            # Get response from advisory agent
            response = await self.advisory_agent.process(query)
            return response.response
            
        except Exception as e:
            logger.error(f"Error processing quick question: {str(e)}")
            return f"I'm sorry, I encountered an error: {str(e)}"

    async def get_quick_answer(self, question: str) -> str:
        """
        Get a quick answer using the advisory agent's quick advice functionality.
        """
        logger.info(f"Getting quick answer for: {question[:100]}...")
        
        try:
            return await self.advisory_agent.get_quick_advice(question)
        except Exception as e:
            logger.error(f"Error getting quick answer: {str(e)}")
            return f"I'm sorry, I encountered an error: {str(e)}"

    async def draft_letter(
        self,
        letter_request: LetterRequest
    ) -> GeneratedLetter:
        """
        Draft a letter based on the provided request.
        """
        logger.info(f"Drafting {letter_request.letter_type} letter")
        
        try:
            query = UserQuery(
                query_type=QueryType.LETTER_DRAFT,
                question=f"Draft {letter_request.letter_type.value} letter"
            )
            result = await self.letter_drafter.process(query, {'letter_request': letter_request})
            logger.info(f"Letter drafted successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error drafting letter: {str(e)}")
            raise

    async def calculate_staircasing(
        self,
        current_share: float,
        additional_share: float,
        property_value: float
    ) -> StaircasingAdvice:
        """
        Calculate staircasing costs and provide advice.
        """
        logger.info(f"Calculating staircasing: {current_share}% + {additional_share}%")
        
        try:
            result = await self.staircasing_advisor.calculate_staircasing(
                current_share, additional_share, property_value
            )
            logger.info(f"Staircasing calculation completed")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating staircasing: {str(e)}")
            raise

    async def _handle_dispute_query(
        self, 
        query: UserQuery, 
        context: Optional[Dict[str, Any]] = None
    ) -> AdvisoryResponse:
        """
        Handle complex dispute resolution queries that require multiple agents.
        """
        logger.info("Processing dispute resolution query")
        
        try:
            # First, research relevant legislation
            legislation_response = await self.legislation_researcher.process(query, context)
            
            # Then get advisory response with legislation context
            enhanced_context = {
                **(context or {}),
                'legislation_research': legislation_response
            }
            
            advisory_response = await self.advisory_agent.process(query, enhanced_context)
            
            logger.info("Dispute resolution query processed successfully")
            return advisory_response
            
        except Exception as e:
            logger.error(f"Error handling dispute query: {str(e)}")
            raise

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
            'version': settings.version,
            'active_cases': len(self.active_cases)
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
                doc_results = await self.rag_service.search(query.question, limit=5)
                document_context = "\n".join([doc.get('text', '') for doc in doc_results])
            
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
            self.active_cases[case_id].updated_at = datetime.now(timezone.utc)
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