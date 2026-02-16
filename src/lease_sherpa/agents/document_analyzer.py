"""
Document Analyzer Agent for processing lease contracts and creating RAG systems.
"""

import os
from typing import Any, Dict, List, Optional

from pydantic import BaseModel
from pydantic_ai import Agent, RunContext

from .base import BaseLeaseAgent
from ..models import (
    DocumentType, 
    LeaseDocument, 
    PropertyDetails, 
    SharedOwnershipDetails,
    UserQuery
)
from ..services.document_processor import DocumentProcessor
from ..services.rag_service import RAGService


class DocumentAnalysisResult(BaseModel):
    """Result of document analysis."""
    document: LeaseDocument
    extracted_text: str
    key_insights: List[str]
    potential_issues: List[str]
    confidence_score: float


class DocumentAnalyzerAgent(BaseLeaseAgent):
    """Agent responsible for analyzing lease documents and creating RAG systems."""
    
    def __init__(self, model_name: Optional[str] = None):
        super().__init__(model_name)
        self.document_processor = DocumentProcessor()
        self.rag_service = RAGService()
        self._setup_agent_tools()
    
    def _get_default_system_prompt(self) -> str:
        return """
        You are a specialist legal document analyzer focused on UK residential lease agreements and shared ownership contracts.
        
        Your expertise includes:
        - Extracting key information from lease documents (property details, dates, financial obligations)
        - Identifying important clauses related to repairs, service charges, ground rent, and restrictions
        - Recognizing shared ownership specific terms (staircasing clauses, rent calculations, nominee provisions)
        - Highlighting potential issues or unusual clauses that may need attention
        - Understanding the structure and terminology of modern UK lease agreements
        
        When analyzing documents:
        1. Extract structured data accurately (dates, amounts, percentages)
        2. Identify and explain key legal concepts in plain English
        3. Flag any unusual or potentially problematic clauses
        4. Consider the practical implications for the leaseholder
        5. Be thorough but prioritize the most important information
        
        Always be precise with financial figures and dates. If information is unclear or missing, state this explicitly.
        """
    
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
        """Process a document analysis query."""
        if not context or 'file_path' not in context:
            raise ValueError("Document analysis requires a file_path in context")
        
        file_path = context['file_path']
        
        # Extract text from document
        extracted_text = await self.document_processor.extract_text(file_path)
        
        # Use agent to analyze the document
        analysis_prompt = f"""
        Analyze the following lease document and extract key information:
        
        Document Text:
        {extracted_text}
        
        Please provide:
        1. A comprehensive analysis of the document
        2. Key insights and important clauses
        3. Any potential issues or concerns
        4. A confidence score for the analysis (0-1)
        
        Focus on practical implications for the leaseholder.
        """
        
        # Get structured analysis from the agent
        result = await self.run_agent(
            analysis_prompt,
            context,
            response_model=DocumentAnalysisResult
        )
        
        # Create RAG entries for the document
        await self.rag_service.add_document(
            document_id=result.document.id,
            text=extracted_text,
            metadata={
                'document_type': result.document.document_type.value,
                'property_address': result.document.property_details.address if result.document.property_details else None,
                'filename': result.document.filename
            }
        )
        
        return result
    
    async def analyze_document(self, file_path: str, document_type: DocumentType) -> DocumentAnalysisResult:
        """Analyze a specific document file."""
        query = UserQuery(
            query_type="general_advice",
            question=f"Analyze this {document_type.value} document"
        )
        
        context = {
            'file_path': file_path,
            'document_type': document_type
        }
        
        return await self.process(query, context)
    
    async def get_document_summary(self, document_id: str) -> str:
        """Get a summary of a previously analyzed document."""
        # Retrieve from RAG service
        relevant_chunks = await self.rag_service.search(
            query=f"document summary for {document_id}",
            document_filter={'document_id': document_id}
        )
        
        if not relevant_chunks:
            return "Document not found or not yet processed."
        
        summary_prompt = f"""
        Based on the following document chunks, provide a concise summary:
        
        {relevant_chunks}
        
        Include:
        - Type of document and property
        - Key financial obligations
        - Important dates and terms
        - Any notable clauses or restrictions
        """
        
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
        
        comparison_prompt = f"""
        Compare the following lease documents and highlight key differences:
        
        {all_chunks}
        
        Focus on:
        - Financial terms (rent, service charges, ground rent)
        - Use restrictions and obligations
        - Repair responsibilities
        - Any unusual or concerning clauses
        - Shared ownership terms (if applicable)
        
        Present findings in a clear, structured format.
        """
        
        return await self.run_agent(comparison_prompt)