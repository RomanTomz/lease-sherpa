"""
Legislation Researcher Agent for finding and analyzing current housing law.
"""

import asyncio
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from ..models import LegislationReference, UserQuery
from ..services.legislation_service import LegislationService


class LegislationSearchResult(BaseModel):
    """Result of legislation search."""
    query: str
    references: List[LegislationReference]
    summary: str
    total_results: int
    search_confidence: float


class LegislationAnalysis(BaseModel):
    """Analysis of how legislation applies to user's situation."""
    applicable_laws: List[LegislationReference]
    analysis: str
    practical_implications: List[str]
    user_rights: List[str]
    recommended_actions: List[str]
    confidence_score: float


class LegislationResearcherAgent(BaseLeaseAgent):
    """Agent responsible for researching current housing legislation."""
    
    def __init__(self, model_name: Optional[str] = None):
        super().__init__(model_name)
        self.legislation_service = LegislationService()
        self._setup_agent_tools()
    
    def _get_default_system_prompt(self) -> str:
        return """
        You are a specialist UK housing law researcher with expertise in residential leasehold and shared ownership legislation.
        
        Your knowledge covers:
        - Leasehold Reform Act 1967 and subsequent amendments
        - Commonhold and Leasehold Reform Act 2002
        - Housing Act 1996 and later versions
        - Shared ownership regulations and guidance
        - Service charge legislation and tribunal cases
        - Ground rent reforms and recent changes
        - Leasehold and shared ownership ombudsman decisions
        - Building safety legislation (post-Grenfell)
        
        When researching legislation:
        1. Find the most current and relevant laws
        2. Explain complex legal concepts in plain English
        3. Focus on practical implications for leaseholders
        4. Identify specific rights and remedies available
        5. Consider recent changes and upcoming reforms
        6. Reference authoritative sources (legislation.gov.uk, tribunal decisions)
        
        Always indicate when legislation is recent, proposed, or under review.
        Distinguish between statutory rights and contractual terms.
        """
    
    def _setup_agent_tools(self) -> None:
        """Setup tools for legislation research."""
        
        @self.agent.tool
        async def search_legislation(
            topic: str, 
            jurisdiction: str = "uk",
            legislation_type: Optional[str] = None
        ) -> List[LegislationReference]:
            """Search for relevant legislation on a specific topic."""
            return await self.legislation_service.search_legislation(
                topic, jurisdiction, legislation_type
            )
        
        @self.agent.tool
        async def get_recent_changes(topic: str) -> List[Dict[str, Any]]:
            """Get recent changes or updates to legislation on a topic."""
            return await self.legislation_service.get_recent_changes(topic)
        
        @self.agent.tool
        async def search_tribunal_cases(topic: str, limit: int = 10) -> List[Dict[str, Any]]:
            """Search for relevant tribunal cases and decisions."""
            return await self.legislation_service.search_tribunal_cases(topic, limit)
        
        @self.agent.tool
        async def get_guidance_documents(topic: str) -> List[Dict[str, Any]]:
            """Get official guidance documents on a topic."""
            return await self.legislation_service.get_guidance_documents(topic)
    
    async def process(
        self, 
        query: UserQuery, 
        context: Optional[Dict[str, Any]] = None
    ) -> LegislationAnalysis:
        """Process a legislation research query."""
        
        # First, search for relevant legislation
        search_result = await self.search_legislation_comprehensive(query.question)
        
        # Analyze how the legislation applies to the user's situation
        analysis_prompt = f"""
        Based on the following user query and relevant legislation, provide a comprehensive analysis:
        
        User Query: {query.question}
        Context: {query.context or 'None provided'}
        
        Relevant Legislation Found:
        {self._format_legislation_references(search_result.references)}
        
        Please analyze:
        1. Which laws specifically apply to this situation
        2. What rights and protections are available
        3. Practical implications and next steps
        4. Any recent changes that affect this area
        5. Potential remedies or courses of action
        
        Focus on actionable advice based on current law.
        """
        
        analysis = await self.run_agent(
            analysis_prompt,
            context,
            response_model=LegislationAnalysis
        )
        
        return analysis
    
    async def search_legislation_comprehensive(self, query: str) -> LegislationSearchResult:
        """Perform comprehensive legislation search."""
        
        # Use multiple search strategies
        search_tasks = [
            self.legislation_service.search_legislation(query),
            self.legislation_service.search_tribunal_cases(query, limit=5),
            self.legislation_service.get_recent_changes(query),
        ]
        
        results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        legislation_refs = results[0] if not isinstance(results[0], Exception) else []
        tribunal_cases = results[1] if not isinstance(results[1], Exception) else []
        recent_changes = results[2] if not isinstance(results[2], Exception) else []
        
        # Convert tribunal cases to legislation references
        for case in tribunal_cases:
            legislation_refs.append(LegislationReference(
                title=case.get('title', 'Tribunal Case'),
                section=case.get('reference'),
                url=case.get('url'),
                summary=case.get('summary', ''),
                relevance_score=case.get('relevance', 0.5)
            ))
        
        # Generate summary
        summary_prompt = f"""
        Summarize the following legislation research results for the query: {query}
        
        Found {len(legislation_refs)} relevant legal sources.
        Recent changes: {len(recent_changes)} items found.
        
        Key findings:
        {self._format_legislation_references(legislation_refs[:5])}  # Top 5 results
        
        Provide a concise summary of the legal landscape for this query.
        """
        
        summary = await self.run_agent(summary_prompt)
        
        return LegislationSearchResult(
            query=query,
            references=legislation_refs,
            summary=summary,
            total_results=len(legislation_refs),
            search_confidence=self._calculate_search_confidence(legislation_refs)
        )
    
    async def get_legislation_updates(self, topic: str) -> str:
        """Get recent updates on specific legislation topics."""
        
        updates = await self.legislation_service.get_recent_changes(topic)
        
        if not updates:
            return f"No recent updates found for {topic}."
        
        update_prompt = f"""
        Summarize the following recent legislation updates for {topic}:
        
        {updates}
        
        Focus on:
        - What has changed
        - When changes take effect
        - Impact on leaseholders/shared owners
        - Any transitional arrangements
        """
        
        return await self.run_agent(update_prompt)
    
    async def compare_rights_with_lease(
        self, 
        lease_clauses: List[Dict[str, Any]], 
        topic: str
    ) -> str:
        """Compare lease terms with statutory rights."""
        
        # Research relevant legislation
        legislation = await self.legislation_service.search_legislation(topic)
        
        comparison_prompt = f"""
        Compare the following lease clauses with current statutory rights:
        
        Lease Clauses:
        {lease_clauses}
        
        Relevant Legislation:
        {self._format_legislation_references(legislation)}
        
        Analysis should cover:
        1. Where lease terms are less favorable than statutory minimums
        2. Any potentially unenforceable clauses
        3. Rights that may override lease terms
        4. Recommended actions to address discrepancies
        
        Be specific about which provisions may be challenged.
        """
        
        return await self.run_agent(comparison_prompt)
    
    def _format_legislation_references(self, refs: List[LegislationReference]) -> str:
        """Format legislation references for prompts."""
        formatted = []
        for ref in refs:
            section_info = f" (Section {ref.section})" if ref.section else ""
            formatted.append(f"- {ref.title}{section_info}: {ref.summary}")
        return "\n".join(formatted)
    
    def _calculate_search_confidence(self, refs: List[LegislationReference]) -> float:
        """Calculate confidence score for search results."""
        if not refs:
            return 0.0
        
        # Average relevance scores
        avg_relevance = sum(ref.relevance_score for ref in refs) / len(refs)
        
        # Bonus for having multiple high-quality sources
        high_quality_count = sum(1 for ref in refs if ref.relevance_score > 0.8)
        quality_bonus = min(high_quality_count * 0.1, 0.3)
        
        return min(avg_relevance + quality_bonus, 1.0)
    
    async def get_emergency_legislation_info(self, urgent_topic: str) -> str:
        """Get critical legislation info for urgent situations."""
        
        # Prioritize immediate protections and remedies
        urgent_search = await self.legislation_service.search_legislation(
            f"urgent {urgent_topic} protection remedies",
        )
        
        urgent_prompt = f"""
        URGENT LEGISLATION QUERY: {urgent_topic}
        
        Found legislation: {self._format_legislation_references(urgent_search)}
        
        Provide IMMEDIATE guidance on:
        1. Emergency protections available NOW
        2. Time-sensitive rights that might be lost
        3. Urgent actions to take
        4. Emergency contacts or services
        5. Deadlines that must be met
        
        Prioritize immediate actionable steps.
        """
        
        return await self.run_agent(urgent_prompt)