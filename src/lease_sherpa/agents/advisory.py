"""
Advisory Agent that combines lease analysis with legislation research to provide personalized advice.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from .document_analyzer import DocumentAnalyzerAgent
from .legislation_researcher import LegislationResearcherAgent
from ..models import AdvisoryResponse, CitedAdvisoryResponse, LegalCitation, LegislationReference, UserQuery
from ..services.rag_service import RAGService
from ..utils.prompt_loader import prompt_loader


class PersonalizedAdvice(BaseModel):
    """Comprehensive personalized advice."""
    situation_summary: str
    legal_analysis: str
    practical_recommendations: List[str]
    immediate_actions: List[str]
    long_term_strategy: List[str]
    risks_and_considerations: List[str]
    confidence_level: float


class AdvisoryAgent(BaseLeaseAgent):
    """Main advisory agent that provides comprehensive guidance."""
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        document_analyzer: Optional[DocumentAnalyzerAgent] = None,
        legislation_researcher: Optional[LegislationResearcherAgent] = None,
        rag_service: Optional[RAGService] = None,
    ):
        super().__init__(model_name)
        if document_analyzer is None:
            raise ValueError("AdvisoryAgent requires a DocumentAnalyzerAgent — pass one via DI")
        if legislation_researcher is None:
            raise ValueError("AdvisoryAgent requires a LegislationResearcherAgent — pass one via DI")
        if rag_service is None:
            raise ValueError("AdvisoryAgent requires a RAGService — pass one via DI")
        self.document_analyzer = document_analyzer
        self.legislation_researcher = legislation_researcher
        self.rag_service = rag_service
    
    def _get_default_system_prompt(self) -> str:
        return prompt_loader.load("advisory", "system")
    
    async def process(
        self, 
        query: UserQuery, 
        context: Optional[Dict[str, Any]] = None
    ) -> AdvisoryResponse:
        """Process a user query and provide comprehensive advice."""
        
        # Step 1: Gather relevant information from user's documents
        lease_context = await self._get_relevant_lease_information(
            query, context.get('document_ids', []) if context else []
        )
        
        # Step 2: Research relevant legislation
        legislation_analysis = await self.legislation_researcher.process(query, context)
        
        # Step 3: Generate personalized advice
        advice = await self._generate_personalized_advice(
            query, lease_context, legislation_analysis
        )
        
        # Step 4: Create comprehensive response
        response = AdvisoryResponse(
            query=query,
            response=advice.situation_summary + "\n\n" + advice.legal_analysis,
            confidence_score=advice.confidence_level,
            relevant_lease_clauses=lease_context.get('clauses', []),
            legislation_references=legislation_analysis.applicable_laws,
            recommended_actions=advice.practical_recommendations + advice.immediate_actions,
            next_steps=advice.long_term_strategy
        )
        
        return response
    
    async def _get_relevant_lease_information(
        self, 
        query: UserQuery, 
        document_ids: List[str]
    ) -> Dict[str, Any]:
        """Extract relevant information from user's lease documents."""
        
        if not document_ids:
            # Search all documents for relevant information
            search_results = await self.rag_service.search(
                query=query.question,
                limit=10
            )
        else:
            # Search specific documents
            search_results = []
            for doc_id in document_ids:
                results = await self.rag_service.search(
                    query=query.question,
                    document_filter={'document_id': doc_id},
                    limit=5
                )
                search_results.extend(results)
        
        # Analyze the retrieved information
        analysis_prompt = prompt_loader.load("advisory", "lease_analysis",
                                           query=query.question,
                                           search_results=search_results)
        
        lease_info = await self.run_agent(analysis_prompt)
        
        return {
            'raw_results': search_results,
            'analysis': lease_info,
            'clauses': self._extract_clauses_from_results(search_results),
            'document_count': len(set(r.get('document_id', 'unknown') for r in search_results))
        }
    
    async def _generate_personalized_advice(
        self,
        query: UserQuery,
        lease_context: Dict[str, Any],
        legislation_analysis: Any
    ) -> PersonalizedAdvice:
        """Generate comprehensive personalized advice."""
        
        advice_prompt = prompt_loader.load("advisory", "personalized_advice",
                                         query=query.question,
                                         context=query.context or 'None',
                                         urgency=query.urgency,
                                         lease_analysis=lease_context.get('analysis', 'No lease documents available'),
                                         legislation_analysis=legislation_analysis.analysis,
                                         user_rights=legislation_analysis.user_rights,
                                         practical_implications=legislation_analysis.practical_implications)
        
        advice = await self.run_agent(
            advice_prompt,
            response_model=PersonalizedAdvice
        )
        
        return advice
    
    async def get_quick_advice(self, question: str, document_ids: Optional[List[str]] = None) -> str:
        """Get quick advice for simple questions."""
        
        query = UserQuery(
            query_type="general_advice",
            question=question
        )
        
        context = {'document_ids': document_ids or []}
        
        # Get relevant lease info quickly
        if document_ids:
            lease_info = await self.rag_service.search(
                query=question,
                document_filter={'document_id': {'$in': document_ids}},
                limit=3
            )
        else:
            lease_info = await self.rag_service.search(query=question, limit=3)
        
        quick_prompt = prompt_loader.load("advisory", "quick_advice",
                                        question=question,
                                        lease_info=lease_info)
        
        return await self.run_agent(quick_prompt)
    
    async def evaluate_position_strength(
        self, 
        situation: str, 
        document_ids: List[str] = None
    ) -> Dict[str, Any]:
        """Evaluate the strength of user's position for a potential dispute."""
        
        query = UserQuery(
            query_type="dispute_resolution",
            question=f"Evaluate position strength for: {situation}"
        )
        
        context = {'document_ids': document_ids or []}
        
        # Get comprehensive analysis
        advisory_response = await self.process(query, context)
        
        strength_prompt = prompt_loader.load("advisory", "position_evaluation",
                                           advisory_response=advisory_response.response,
                                           situation=situation)
        
        evaluation = await self.run_agent(strength_prompt)
        
        return {
            'situation': situation,
            'evaluation': evaluation,
            'supporting_analysis': advisory_response,
            'confidence': advisory_response.confidence_score
        }
    
    async def get_cost_benefit_analysis(
        self, 
        proposed_action: str, 
        context_info: Dict[str, Any]
    ) -> str:
        """Analyze costs and benefits of a proposed course of action."""
        
        analysis_prompt = prompt_loader.load("advisory", "cost_benefit_analysis",
                                           proposed_action=proposed_action,
                                           context_info=context_info)
        
        return await self.run_agent(analysis_prompt)
    

    async def process_with_citations(
        self,
        query: UserQuery,
        citations: List[LegalCitation],
        document_context: str = "",
    ) -> CitedAdvisoryResponse:
        """Generate an advisory response that preserves legal citations and confidence."""
        context = query.context or "No additional context provided"
        lease_context = document_context if document_context else "No supporting lease excerpts found"

        prompt = (
            "Provide practical UK housing guidance.\n"
            f"Question: {query.question}\n"
            f"Context: {context}\n"
            f"Document context: {lease_context}\n"
            "Keep recommendations specific and include any constraints where certainty is low."
        )

        advice_text = await self.run_agent(prompt)

        confidence = "high" if len(citations) >= 3 else "medium"
        limitations: List[str] = []
        if not document_context:
            confidence = "low" if not citations else confidence
            limitations.append("No document excerpts were available for this answer")
        if not citations:
            confidence = "low"
            limitations.append("No authoritative legal citations were retrieved")

        return CitedAdvisoryResponse(
            advice=advice_text,
            citations=citations,
            confidence_level=confidence,
            limitations=limitations,
            recommended_actions=[
                "Verify key points against your lease and cited legislation",
                "Seek qualified legal advice before formal proceedings",
            ],
        )

    def _extract_clauses_from_results(self, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract structured clause information from search results."""
        clauses = []
        for result in search_results:
            if 'clause' in result.get('metadata', {}):
                clauses.append({
                    'text': result.get('text', ''),
                    'clause_number': result['metadata'].get('clause_number'),
                    'clause_title': result['metadata'].get('clause_title'),
                    'document_id': result.get('document_id'),
                    'relevance_score': result.get('score', 0.0)
                })
        return clauses