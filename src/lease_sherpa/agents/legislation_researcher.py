"""
Legislation Researcher Agent for finding and analyzing current housing law.
"""

import asyncio
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from ..models import LegalCitation, LegislationReference, UserQuery
from ..services.legislation_service import LegislationService
from ..utils.prompt_loader import prompt_loader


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
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        legislation_service: Optional[LegislationService] = None,
    ):
        super().__init__(model_name)
        self.legislation_service = legislation_service or LegislationService()
    
    def _get_default_system_prompt(self) -> str:
        return prompt_loader.load("legislation_researcher", "system")
    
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
        analysis_prompt = prompt_loader.load("legislation_researcher", "analysis",
                                           query=query.question,
                                           context=query.context or 'None provided',
                                           legislation_references=self._format_legislation_references(search_result.references))
        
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
        summary_prompt = prompt_loader.load("legislation_researcher", "summary",
                                          query=query,
                                          total_results=len(legislation_refs),
                                          recent_changes_count=len(recent_changes),
                                          legislation_references=self._format_legislation_references(legislation_refs[:5]))
        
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
        
        update_prompt = prompt_loader.load("legislation_researcher", "updates",
                                          topic=topic,
                                          updates=updates)
        
        return await self.run_agent(update_prompt)
    
    async def compare_rights_with_lease(
        self, 
        lease_clauses: List[Dict[str, Any]], 
        topic: str
    ) -> str:
        """Compare lease terms with statutory rights."""
        
        # Research relevant legislation
        legislation = await self.legislation_service.search_legislation(topic)
        
        comparison_prompt = prompt_loader.load("legislation_researcher", "comparison",
                                              lease_clauses=lease_clauses,
                                              legislation_references=self._format_legislation_references(legislation))
        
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
        
        urgent_prompt = prompt_loader.load("legislation_researcher", "emergency",
                                          urgent_topic=urgent_topic,
                                          urgent_search_legislation=self._format_legislation_references(urgent_search))
        
        return await self.run_agent(urgent_prompt)

    async def research_with_citations(self, question: str) -> Dict[str, Any]:
        """Return citation-ready legislation findings for advisory flows."""
        result = await self.search_legislation_comprehensive(question)
        citations = [
            LegalCitation(
                source_type="legislation",
                title=ref.title,
                section=ref.section,
                url=ref.url or "https://www.legislation.gov.uk/",
                relevance_score=ref.relevance_score,
            )
            for ref in result.references
            if ref.url
        ]
        return {
            "summary": result.summary,
            "confidence": result.search_confidence,
            "citations": citations,
        }
