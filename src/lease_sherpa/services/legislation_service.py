"""
Legislation service for researching UK housing law and regulations.
"""

import asyncio
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup
from loguru import logger

from ..core.config import settings
from ..models import LegislationReference


class LegislationService:
    """Service for researching current housing legislation and legal updates."""
    
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "User-Agent": "LeaseSherpaBot/1.0 (Legal Research Tool)"
            }
        )
        
        # API endpoints
        self.legislation_base = settings.legislation_gov_api
        self.gov_uk_base = settings.gov_uk_api_base
        
        # Common legislation sources
        self.key_housing_acts = {
            "Leasehold Reform Act 1967": "ukpga/1967/35",
            "Housing Act 1996": "ukpga/1996/52", 
            "Commonhold and Leasehold Reform Act 2002": "ukpga/2002/15",
            "Housing and Regeneration Act 2008": "ukpga/2008/17",
            "Leasehold Reform (Ground Rent) Act 2022": "ukpga/2022/1"
        }
        
        logger.info("LegislationService initialized")
    
    async def search_legislation(
        self,
        topic: str,
        jurisdiction: str = "uk",
        legislation_type: Optional[str] = None
    ) -> List[LegislationReference]:
        """Search for relevant legislation on a specific topic."""
        
        logger.info(f"Searching legislation for topic: {topic}")
        
        results = []
        
        # Search multiple sources in parallel
        search_tasks = [
            self._search_legislation_gov_uk(topic),
            self._search_gov_uk_guidance(topic),
            self._search_key_housing_acts(topic)
        ]
        
        task_results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Combine results from all sources
        for task_result in task_results:
            if isinstance(task_result, list):
                results.extend(task_result)
            elif isinstance(task_result, Exception):
                logger.warning(f"Search task failed: {str(task_result)}")
        
        # Remove duplicates and sort by relevance
        unique_results = self._deduplicate_results(results)
        return sorted(unique_results, key=lambda x: x.relevance_score, reverse=True)[:10]
    
    async def _search_legislation_gov_uk(self, topic: str) -> List[LegislationReference]:
        """Search legislation.gov.uk for relevant acts and regulations."""
        
        search_url = f"{self.legislation_base}/changes/affected"
        
        try:
            # Search for legislation containing key terms
            housing_terms = self._extract_housing_keywords(topic)
            
            results = []
            for term in housing_terms:
                url = f"{self.legislation_base}/search"
                params = {
                    "text": term,
                    "title": "housing leasehold shared ownership",
                    "type": "ukpga"  # UK Public General Acts
                }
                
                response = await self.client.get(url, params=params)
                if response.status_code == 200:
                    legislation_refs = self._parse_legislation_search(response.text, topic)
                    results.extend(legislation_refs)
            
            return results[:5]  # Limit results from this source
            
        except Exception as e:
            logger.error(f"Error searching legislation.gov.uk: {str(e)}")
            return []
    
    async def _search_gov_uk_guidance(self, topic: str) -> List[LegislationReference]:
        """Search gov.uk for guidance documents and policy updates."""
        
        try:
            # Gov.uk search API (simplified approach)
            search_terms = f"housing {topic} leasehold guidance"
            
            # Note: Gov.uk doesn't have a public API, so this is a simplified approach
            # In practice, you'd need to use web scraping or official APIs
            
            results = []
            
            if not settings.allow_mock_legislation_data:
                logger.warning("Live gov.uk guidance search is not yet implemented; mock fallback disabled")
                return []

            # Mock fallback guidance documents
            guidance_docs = [
                {
                    "title": "Leasehold property: Service charges guide",
                    "url": f"{self.gov_uk_base}/leasehold-property/service-charges",
                    "summary": "Guidance on service charges for leasehold properties",
                    "type": "guidance"
                },
                {
                    "title": "Shared ownership: buying, improving and selling",
                    "url": f"{self.gov_uk_base}/shared-ownership-scheme",
                    "summary": "Official guidance on shared ownership schemes",
                    "type": "guidance"
                }
            ]
            
            # Filter guidance docs based on topic relevance
            for doc in guidance_docs:
                relevance = self._calculate_topic_relevance(topic, doc["title"] + " " + doc["summary"])
                if relevance > 0.3:
                    results.append(LegislationReference(
                        title=doc["title"],
                        url=doc["url"],
                        summary=doc["summary"],
                        relevance_score=relevance
                    ))
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching gov.uk guidance: {str(e)}")
            return []
    
    async def _search_key_housing_acts(self, topic: str) -> List[LegislationReference]:
        """Search within key housing acts for relevant sections."""
        
        results = []
        
        for act_title, act_path in self.key_housing_acts.items():
            relevance = self._calculate_topic_relevance(topic, act_title)
            
            if relevance > 0.2:  # Act seems relevant
                try:
                    # Get sections of the act that might be relevant
                    sections = await self._get_relevant_act_sections(act_path, topic)
                    
                    for section in sections:
                        results.append(LegislationReference(
                            title=f"{act_title} - {section['title']}",
                            section=section['number'],
                            url=f"{self.legislation_base}/{act_path}/{section['number']}",
                            summary=section['summary'],
                            relevance_score=relevance * section['relevance']
                        ))
                        
                except Exception as e:
                    logger.warning(f"Error searching {act_title}: {str(e)}")
                    continue
        
        return results
    
    async def _get_relevant_act_sections(self, act_path: str, topic: str) -> List[Dict[str, Any]]:
        """Get sections of a specific act that are relevant to the topic."""
        
        # TODO: Replace with live section retrieval from legislation.gov.uk APIs.
        if not settings.allow_mock_legislation_data:
            return []

        # Mock fallback data based on common sections
        
        section_mappings = {
            "ukpga/1967/35": [  # Leasehold Reform Act 1967
                {
                    "number": "1",
                    "title": "Right to acquire freehold",
                    "summary": "Conditions under which leaseholders can buy their freehold",
                    "keywords": ["freehold", "acquisition", "right to buy"]
                },
                {
                    "number": "9",
                    "title": "Terms of acquisition",
                    "summary": "Price and terms for freehold acquisition",
                    "keywords": ["price", "valuation", "terms"]
                }
            ],
            "ukpga/2002/15": [  # Commonhold and Leasehold Reform Act 2002
                {
                    "number": "150",
                    "title": "Service charges: consultation requirements",
                    "summary": "Requirements for consulting leaseholders on major works",
                    "keywords": ["service charge", "consultation", "major works"]
                },
                {
                    "number": "158",
                    "title": "Right to acquire freehold of house",
                    "summary": "Extension of freehold rights to more properties", 
                    "keywords": ["freehold", "house", "qualification"]
                }
            ]
        }
        
        sections = section_mappings.get(act_path, [])
        relevant_sections = []
        
        topic_lower = topic.lower()
        
        for section in sections:
            # Calculate relevance based on keywords matching
            keyword_matches = sum(1 for keyword in section['keywords'] if keyword in topic_lower)
            title_relevance = self._calculate_topic_relevance(topic, section['title'])
            
            section_relevance = min((keyword_matches * 0.3) + title_relevance, 1.0)
            
            if section_relevance > 0.2:
                section['relevance'] = section_relevance
                relevant_sections.append(section)
        
        return relevant_sections
    
    async def get_recent_changes(self, topic: str) -> List[Dict[str, Any]]:
        """Get recent changes or updates to legislation on a topic."""
        
        logger.info(f"Getting recent changes for: {topic}")
        
        if not settings.allow_mock_legislation_data:
            logger.warning("Recent legislation changes require live integration; mock fallback disabled")
            return []

        # Mock fallback recent changes
        recent_changes = [
            {
                "title": "Leasehold Reform (Ground Rent) Act 2022",
                "date": "2022-06-30",
                "summary": "New restrictions on ground rent charges for new leases",
                "impact": "Ground rent limited to peppercorn rent for new residential leases",
                "effective_date": "2022-06-30"
            },
            {
                "title": "Building Safety Act 2022", 
                "date": "2022-04-28",
                "summary": "New building safety regime following Grenfell Tower fire",
                "impact": "Enhanced safety requirements and liability for building owners",
                "effective_date": "2023-10-01"
            }
        ]
        
        # Filter based on topic relevance
        relevant_changes = []
        for change in recent_changes:
            relevance = self._calculate_topic_relevance(
                topic, 
                change['title'] + " " + change['summary']
            )
            if relevance > 0.3:
                change['relevance'] = relevance
                relevant_changes.append(change)
        
        return relevant_changes
    
    async def search_tribunal_cases(self, topic: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for relevant tribunal cases and decisions."""
        
        logger.info(f"Searching tribunal cases for: {topic}")
        
        if not settings.allow_mock_legislation_data:
            logger.warning("Tribunal case search requires live integration; mock fallback disabled")
            return []

        # Mock fallback tribunal cases
        tribunal_cases = [
            {
                "title": "Avon Ground Rents Ltd v Child [2018] UKUT 204 (LC)",
                "reference": "[2018] UKUT 204 (LC)",
                "summary": "Ground rent demands and section 166 notices",
                "url": "https://tribunals.judiciary.gov.uk/decisions/avon-ground-rents-ltd-v-child",
                "keywords": ["ground rent", "section 166", "demands"],
                "date": "2018-07-12"
            },
            {
                "title": "Martins v Secretaries of State [2021] UKUT 157 (LC)",
                "reference": "[2021] UKUT 157 (LC)", 
                "summary": "Service charge consultation requirements for major works",
                "url": "https://tribunals.judiciary.gov.uk/decisions/martins-v-secretaries",
                "keywords": ["service charge", "consultation", "section 20"],
                "date": "2021-06-15"
            }
        ]
        
        # Score cases by relevance
        scored_cases = []
        topic_lower = topic.lower()
        
        for case in tribunal_cases:
            # Calculate relevance score
            keyword_score = sum(0.2 for keyword in case['keywords'] if keyword in topic_lower)
            title_score = self._calculate_topic_relevance(topic, case['title'])
            summary_score = self._calculate_topic_relevance(topic, case['summary'])
            
            total_score = min(keyword_score + title_score + summary_score, 1.0)
            
            if total_score > 0.2:
                case['relevance'] = total_score
                scored_cases.append(case)
        
        # Sort by relevance and return top results
        scored_cases.sort(key=lambda x: x['relevance'], reverse=True)
        return scored_cases[:limit]
    
    async def get_guidance_documents(self, topic: str) -> List[Dict[str, Any]]:
        """Get official guidance documents on a topic."""
        
        if not settings.allow_mock_legislation_data:
            logger.warning("Guidance document retrieval requires live integration; mock fallback disabled")
            return []

        # Mock fallback guidance documents
        guidance_docs = [
            {
                "title": "Leasehold Advisory Service - Service Charges Guide",
                "source": "Leasehold Advisory Service",
                "url": "https://www.lease-advice.org/advice-guide/service-charges/",
                "summary": "Comprehensive guide to understanding service charges",
                "type": "advisory_guide"
            },
            {
                "title": "Help to Buy: Shared Ownership Guidance",
                "source": "Homes England",
                "url": "https://www.gov.uk/shared-ownership-scheme",
                "summary": "Official guidance on shared ownership schemes",
                "type": "government_guidance"
            }
        ]
        
        relevant_docs = []
        for doc in guidance_docs:
            relevance = self._calculate_topic_relevance(topic, doc['title'] + " " + doc['summary'])
            if relevance > 0.3:
                doc['relevance'] = relevance
                relevant_docs.append(doc)
        
        return relevant_docs
    
    def _extract_housing_keywords(self, topic: str) -> List[str]:
        """Extract housing-related keywords from a topic."""
        
        housing_keywords = {
            'leasehold', 'freehold', 'shared ownership', 'service charge',
            'ground rent', 'staircasing', 'lease extension', 'enfranchisement',
            'right to manage', 'commonhold', 'housing association', 'major works',
            'consultation', 'tribunal', 'section 20', 'section 166'
        }
        
        topic_words = set(topic.lower().split())
        matched_keywords = list(topic_words.intersection(housing_keywords))
        
        # Add the full topic as well
        matched_keywords.append(topic.lower())
        
        return matched_keywords[:5]  # Limit to prevent too broad searches
    
    def _calculate_topic_relevance(self, topic: str, text: str) -> float:
        """Calculate how relevant a text is to the given topic."""
        
        topic_words = set(topic.lower().split())
        text_words = set(text.lower().split())
        
        # Simple relevance calculation
        common_words = topic_words.intersection(text_words)
        
        if not topic_words:
            return 0.0
        
        base_score = len(common_words) / len(topic_words)
        
        # Bonus for exact topic match
        if topic.lower() in text.lower():
            base_score += 0.3
        
        return min(base_score, 1.0)
    
    def _parse_legislation_search(self, html_content: str, topic: str) -> List[LegislationReference]:
        """Parse search results from legislation.gov.uk."""
        
        # This would parse actual HTML from legislation.gov.uk
        # Simplified implementation for demonstration
        
        results = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Look for search result items (this would need to match actual HTML structure)
            result_items = soup.find_all('div', class_='search-result')
            
            for item in result_items:
                title_elem = item.find('h3')
                summary_elem = item.find('p')
                link_elem = item.find('a')
                
                if title_elem and link_elem:
                    title = title_elem.get_text(strip=True)
                    summary = summary_elem.get_text(strip=True) if summary_elem else ""
                    url = urljoin(self.legislation_base, link_elem.get('href', ''))
                    
                    relevance = self._calculate_topic_relevance(topic, title + " " + summary)
                    
                    if relevance > 0.2:
                        results.append(LegislationReference(
                            title=title,
                            url=url,
                            summary=summary,
                            relevance_score=relevance
                        ))
        
        except Exception as e:
            logger.warning(f"Error parsing legislation search results: {str(e)}")
        
        return results
    
    def _deduplicate_results(self, results: List[LegislationReference]) -> List[LegislationReference]:
        """Remove duplicate legislation references."""
        
        seen_titles = set()
        unique_results = []
        
        for result in results:
            # Simple deduplication based on title similarity
            title_key = result.title.lower().strip()
            
            if title_key not in seen_titles:
                seen_titles.add(title_key)
                unique_results.append(result)
        
        return unique_results
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
        logger.info("LegislationService client closed")