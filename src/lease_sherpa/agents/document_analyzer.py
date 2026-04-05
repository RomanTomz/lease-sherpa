"""
Document Analyzer Agent for processing lease contracts and creating RAG systems.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from ..models import (
    DocumentType, 
    LeaseDocument, 
    PropertyDetails, 
    SharedOwnershipDetails,
    UserQuery,
    QueryType
)
from ..services.document_processor import DocumentProcessor
from ..services.rag_service import RAGService
from ..utils.prompt_loader import prompt_loader


class DocumentAnalysisResult(BaseModel):
    """Result of document analysis."""
    document: LeaseDocument
    extracted_text: str
    key_insights: List[str]
    potential_issues: List[str]
    confidence_score: float


class DocumentAnalyzerAgent(BaseLeaseAgent):
    """Agent responsible for analyzing lease documents and creating RAG systems."""
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        document_processor: Optional[DocumentProcessor] = None,
        rag_service: Optional[RAGService] = None,
    ):
        super().__init__(model_name)
        if document_processor is None:
            raise ValueError("DocumentAnalyzerAgent requires a DocumentProcessor — pass one via DI")
        if rag_service is None:
            raise ValueError("DocumentAnalyzerAgent requires a RAGService — pass one via DI")
        self.document_processor = document_processor
        self.rag_service = rag_service
    
    def _get_default_system_prompt(self) -> str:
        return prompt_loader.load("document_analyzer", "system")
    
    def _setup_agent_tools(self) -> None:
        """Setup tools specific to document analysis."""
        
        @self.agent.tool
        async def extract_property_details(text: str) -> PropertyDetails:
            """Extract property details from lease text."""
            # This would integrate with the document processor
            return await self.document_processor.extract_property_details(text)
        
        @self.agent.tool 
        async def extract_shared_ownership_details(text: str) -> Optional[SharedOwnershipDetails]:
            """Extract shared ownership specific details if applicable."""
            return await self.document_processor.extract_shared_ownership_details(text)
        
        @self.agent.tool
        async def identify_key_clauses(text: str) -> List[Dict[str, Any]]:
            """Identify and extract key clauses from the lease."""
            return await self.document_processor.identify_key_clauses(text)
    
    async def process(
        self,
        query: UserQuery,
        context: Optional[Dict[str, Any]] = None
    ) -> DocumentAnalysisResult:
        """Process a document analysis query using deterministic extraction."""
        if not context or 'file_path' not in context:
            raise ValueError("Document analysis requires a file_path in context")

        file_path = context['file_path']
        document_type = context.get('document_type', DocumentType.LEASE_AGREEMENT)

        extracted_text = await self.document_processor.extract_text(file_path)
        document = await self.document_processor.create_lease_document(
            file_path=file_path,
            document_type=document_type,
            extracted_text=extracted_text,
        )

        key_insights = self._build_key_insights(document)
        potential_issues = self._identify_potential_issues(document, extracted_text)
        confidence_score = self._calculate_confidence_score(document, extracted_text)

        try:
            await self.rag_service.add_document(
                document_id=document.id,
                text=extracted_text,
                metadata={
                    'document_type': document.document_type.value,
                    'property_address': document.property_details.address if document.property_details else None,
                    'filename': document.filename,
                },
            )
        except Exception as exc:
            potential_issues.append(
                f"Document was analyzed but could not be added to the search index: {exc}"
            )

        return DocumentAnalysisResult(
            document=document,
            extracted_text=extracted_text,
            key_insights=key_insights,
            potential_issues=potential_issues,
            confidence_score=confidence_score,
        )

    async def analyze_document(self, file_path: str, document_type: DocumentType) -> DocumentAnalysisResult:
        """Analyze a specific document file."""
        query = UserQuery(
            query_type=QueryType.GENERAL_ADVICE,
            question=f"Analyze this {document_type.value} document",
        )

        context = {
            'file_path': file_path,
            'document_type': document_type,
        }

        return await self.process(query, context)

    def _build_key_insights(self, document: LeaseDocument) -> List[str]:
        """Build user-facing highlights from extracted structured document data."""
        insights: List[str] = []

        if document.property_details:
            property_details = document.property_details
            if property_details.address:
                insights.append(f"Property address identified: {property_details.address}")
            if property_details.tenure_type:
                insights.append(f"Tenure type: {property_details.tenure_type.value.replace('_', ' ')}")
            if property_details.ground_rent is not None:
                insights.append(f"Ground rent extracted: £{property_details.ground_rent}")
            if property_details.service_charge is not None:
                insights.append(f"Service charge extracted: £{property_details.service_charge}")

        if document.shared_ownership_details:
            so_details = document.shared_ownership_details
            insights.append(
                f"Shared ownership share identified: {so_details.share_percentage}%"
            )
            if so_details.staircasing_allowed:
                insights.append("Staircasing appears to be permitted in the document")

        if document.key_clauses:
            top_clause_types = sorted({clause['clause_type'] for clause in document.key_clauses[:8]})
            insights.append(
                "Key clause categories detected: " + ", ".join(ct.replace('_', ' ') for ct in top_clause_types)
            )

        if not insights:
            insights.append("Document text extracted, but limited structured lease details were detected")

        return insights

    def _identify_potential_issues(self, document: LeaseDocument, extracted_text: str) -> List[str]:
        """Flag common issues that reduce confidence or need manual review."""
        issues: List[str] = []

        if len(extracted_text.strip()) < 500:
            issues.append("Low text volume extracted; review the source PDF quality or OCR output")

        if not document.property_details:
            issues.append("Property details were not fully identified; manual review is recommended")
        else:
            if document.property_details.lease_start_date and not document.property_details.lease_end_date:
                issues.append("Lease start date found but lease end date was not detected")
            if document.property_details.ground_rent is None:
                issues.append("Ground rent amount could not be extracted automatically")
            if document.property_details.service_charge is None:
                issues.append("Service charge amount could not be extracted automatically")

        if not document.key_clauses:
            issues.append("No key clauses were extracted; verify document formatting and section headings")

        return issues

    def _calculate_confidence_score(self, document: LeaseDocument, extracted_text: str) -> float:
        """Estimate extraction confidence based on structured signal coverage."""
        score = 0.35

        if len(extracted_text.strip()) >= 1500:
            score += 0.15
        elif len(extracted_text.strip()) >= 500:
            score += 0.1

        if document.property_details:
            score += 0.2
            if document.property_details.ground_rent is not None:
                score += 0.05
            if document.property_details.service_charge is not None:
                score += 0.05

        if document.shared_ownership_details:
            score += 0.1

        if document.key_clauses:
            score += 0.15

        return min(round(score, 2), 0.98)
    
    async def get_document_summary(self, document_id: str) -> str:
        """Get a summary of a previously analyzed document."""
        # Retrieve from RAG service
        relevant_chunks = await self.rag_service.search(
            query=f"document summary for {document_id}",
            document_filter={'document_id': document_id}
        )
        
        if not relevant_chunks:
            return "Document not found or not yet processed."
        
        summary_prompt = prompt_loader.load("document_analyzer", "summary",
                                          relevant_chunks=relevant_chunks)
        
        return await self.run_agent(summary_prompt)
    
    async def compare_documents(self, document_ids: List[str]) -> str:
        """Compare multiple documents and highlight differences."""
        if len(document_ids) < 2:
            raise ValueError("Need at least 2 documents to compare")
        
        # Get document data from RAG service
        all_chunks = []
        for doc_id in document_ids:
            chunks = await self.rag_service.search(
                query=f"document content {doc_id}",
                document_filter={'document_id': doc_id}
            )
            all_chunks.append((doc_id, chunks))
        
        comparison_prompt = prompt_loader.load("document_analyzer", "comparison",
                                             document_chunks=all_chunks)
        
        return await self.run_agent(comparison_prompt)
