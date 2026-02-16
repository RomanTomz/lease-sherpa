"""
Advisory Agent that combines lease analysis with legislation research to provide personalized advice.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from .document_analyzer import DocumentAnalyzerAgent
from .legislation_researcher import LegislationResearcherAgent
from ..models import AdvisoryResponse, LegislationReference, UserQuery
from ..services.rag_service import RAGService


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
    
    def __init__(self, model_name: Optional[str] = None):
        super().__init__(model_name)
        self.document_analyzer = DocumentAnalyzerAgent()
        self.legislation_researcher = LegislationResearcherAgent()
        self.rag_service = RAGService()
    
    def _get_default_system_prompt(self) -> str:
        return """
        You are an expert housing advisor specializing in UK residential leasehold and shared ownership matters.
        
        Your role is to provide comprehensive, practical advice by combining:
        - Specific lease terms and conditions from the user's documents
        - Current housing legislation and statutory rights
        - Practical experience with similar situations
        - Risk assessment and strategic planning
        
        Your advice should be:
        1. Personalized to the user's specific situation and lease terms
        2. Based on current legislation and established legal precedent
        3. Practical and actionable with clear next steps
        4. Balanced, highlighting both opportunities and risks
        5. Written in plain English, avoiding unnecessary legal jargon
        
        Always consider:
        - The user's rights under both their lease and statute
        - Potential costs, timescales, and realistic outcomes
        - Alternative approaches and their pros/cons
        - When professional legal advice might be needed
        - The strength of the user's position
        
        Be honest about limitations and uncertainties. If a situation requires specialist legal advice, say so clearly.
        """
    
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
        analysis_prompt = f"""
        Based on the user's query: "{query.question}"
        
        Extract relevant information from these lease document excerpts:
        {search_results}
        
        Identify:
        1. Specific clauses that relate to the user's question
        2. Key dates, amounts, and percentages
        3. Relevant restrictions or obligations
        4. Any ambiguous or potentially problematic terms
        
        Focus on information that directly impacts the user's situation.
        """
        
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
        
        advice_prompt = f"""
        Provide comprehensive advice for this user situation:
        
        USER QUERY: {query.question}
        ADDITIONAL CONTEXT: {query.context or 'None'}
        URGENCY: {query.urgency}
        
        THEIR LEASE INFORMATION:
        {lease_context.get('analysis', 'No lease documents available')}
        
        RELEVANT LEGISLATION:
        {legislation_analysis.analysis}
        User Rights: {legislation_analysis.user_rights}
        
        PRACTICAL IMPLICATIONS:
        {legislation_analysis.practical_implications}
        
        Provide a complete advisory response covering:
        1. Clear summary of their situation
        2. Legal analysis combining lease terms and statutory rights
        3. Practical recommendations prioritized by importance
        4. Immediate actions they should take
        5. Long-term strategic considerations
        6. Potential risks and what to watch out for
        
        Be specific about costs, timescales, and realistic outcomes.
        Indicate confidence level based on clarity of law and strength of position.
        """
        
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
        
        quick_prompt = f"""
        Provide concise advice for: {question}
        
        Relevant lease information: {lease_info}
        
        Give a brief but practical response covering:
        - Key point from their lease (if relevant)
        - Their main rights/options
        - Recommended next step
        
        Keep it under 200 words.
        """
        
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
        
        strength_prompt = f"""
        Based on this analysis: {advisory_response.response}
        
        Evaluate the strength of the user's position for: {situation}
        
        Consider:
        - Legal merits based on lease terms and statute
        - Quality of evidence available
        - Precedent and tribunal decisions
        - Practical factors (costs, time, stress)
        - Likelihood of success
        
        Provide:
        1. Overall strength rating (1-10)
        2. Key strengths in their position
        3. Main weaknesses or risks
        4. Critical evidence needed
        5. Recommended approach (negotiate, formal complaint, tribunal, etc.)
        """
        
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
        
        analysis_prompt = f"""
        Analyze the costs and benefits of: {proposed_action}
        
        Context: {context_info}
        
        Consider:
        COSTS:
        - Financial (legal fees, tribunal fees, time off work)
        - Time commitment and stress
        - Risk of adverse costs if unsuccessful
        - Damage to ongoing relationships
        
        BENEFITS:
        - Potential financial savings/compensation
        - Precedent value for future issues
        - Peace of mind and resolution
        - Improved living conditions
        
        ALTERNATIVES:
        - Negotiation and compromise options
        - Alternative dispute resolution
        - Regulatory complaints
        
        Provide a balanced assessment with realistic estimates where possible.
        """
        
        return await self.run_agent(analysis_prompt)
    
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