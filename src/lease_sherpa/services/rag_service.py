"""
RAG (Retrieval-Augmented Generation) service for managing document embeddings and search.
"""

import uuid
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from loguru import logger

from ..core.config import settings


class RAGService:
    """Service for managing document embeddings and retrieval."""
    
    def __init__(self, embeddings_service=None):
        # Use injected embeddings or create new one
        self.embeddings = embeddings_service or OpenAIEmbeddings(
            openai_api_key=settings.openai_api_key
        )
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Initialize ChromaDB with explicit embedding function
        self.chroma_client = chromadb.PersistentClient(
            path=settings.vector_db_path,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                is_persistent=True
            )
        )
        
        # Get or create collection with embedding function
        self.collection = self._get_or_create_collection()
        logger.info("RAGService initialized with ChromaDB and OpenAI embeddings")
    
    def _get_or_create_collection(self):
        """Get existing collection or create new one with proper embedding function."""
        from chromadb.utils import embedding_functions
        
        # Create OpenAI embedding function for ChromaDB
        openai_ef = embedding_functions.OpenAIEmbeddingFunction(
            api_key=settings.openai_api_key,
            model_name="text-embedding-3-small"  # Updated to latest model
        )
        
        try:
            collection = self.chroma_client.get_collection(
                name=settings.vector_db_collection,
                embedding_function=openai_ef
            )
            logger.info(f"Using existing collection: {settings.vector_db_collection}")
        except Exception:
            collection = self.chroma_client.create_collection(
                name=settings.vector_db_collection,
                embedding_function=openai_ef,
                metadata={"description": "Lease documents and related content"}
            )
            logger.info(f"Created new collection: {settings.vector_db_collection}")
        
        return collection
    
    async def add_document(
        self,
        document_id: str,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """
        Add a document to the RAG system by chunking and embedding it.
        
        Args:
            document_id: Unique identifier for the document
            text: Full text content of the document
            metadata: Optional metadata to associate with chunks
            
        Returns:
            List of chunk IDs that were created
        """
        logger.info(f"Adding document {document_id} to RAG system")
        
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        logger.info(f"Split document into {len(chunks)} chunks")
        
        # Prepare data for ChromaDB
        chunk_ids = []
        documents = []
        metadatas = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{document_id}_chunk_{i}"
            chunk_ids.append(chunk_id)
            documents.append(chunk)
            
            chunk_metadata = {
                "document_id": document_id,
                "chunk_index": i,
                "chunk_length": len(chunk)
            }
            
            if metadata:
                chunk_metadata.update(metadata)
            
            metadatas.append(chunk_metadata)
        
        # Add to ChromaDB (it will handle embeddings automatically)
        self.collection.add(
            ids=chunk_ids,
            documents=documents,
            metadatas=metadatas
        )
        
        logger.info(f"Added {len(chunk_ids)} chunks for document {document_id}")
        return chunk_ids
    
    async def search(
        self,
        query: str,
        limit: int = 5,
        document_filter: Optional[Dict[str, Any]] = None,
        min_similarity: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant document chunks.
        
        Args:
            query: Search query text
            limit: Maximum number of results to return
            document_filter: Optional filter for document metadata
            min_similarity: Minimum similarity threshold
            
        Returns:
            List of relevant chunks with metadata and scores
        """
        logger.info(f"Searching RAG system for: {query[:100]}...")
        
        # Prepare ChromaDB query
        where_clause = None
        if document_filter:
            where_clause = document_filter
        
        # Query ChromaDB
        results = self.collection.query(
            query_texts=[query],
            n_results=limit,
            where=where_clause
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results['ids'][0])):
            result = {
                'id': results['ids'][0][i],
                'text': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if 'distances' in results else 0.0,
                'score': 1.0 - results['distances'][0][i] if 'distances' in results else 1.0
            }
            
            # Apply similarity threshold
            if result['score'] >= min_similarity:
                formatted_results.append(result)
        
        logger.info(f"Found {len(formatted_results)} relevant chunks")
        return formatted_results
    
    async def get_document_chunks(self, document_id: str) -> List[Dict[str, Any]]:
        """Get all chunks for a specific document."""
        
        results = self.collection.get(
            where={"document_id": document_id},
            include=["documents", "metadatas"]
        )
        
        chunks = []
        for i in range(len(results['ids'])):
            chunk = {
                'id': results['ids'][i],
                'text': results['documents'][i],
                'metadata': results['metadatas'][i]
            }
            chunks.append(chunk)
        
        # Sort by chunk index
        chunks.sort(key=lambda x: x['metadata'].get('chunk_index', 0))
        return chunks
    
    async def delete_document(self, document_id: str) -> int:
        """Delete all chunks for a document."""
        logger.info(f"Deleting document {document_id} from RAG system")
        
        # Get all chunk IDs for this document
        results = self.collection.get(
            where={"document_id": document_id}
        )
        
        chunk_ids = results['ids']
        
        if chunk_ids:
            self.collection.delete(ids=chunk_ids)
            logger.info(f"Deleted {len(chunk_ids)} chunks for document {document_id}")
        
        return len(chunk_ids)
    
    async def update_document(
        self,
        document_id: str,
        text: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[str]:
        """Update a document by deleting old chunks and adding new ones."""
        logger.info(f"Updating document {document_id}")
        
        # Delete existing chunks
        await self.delete_document(document_id)
        
        # Add updated chunks
        return await self.add_document(document_id, text, metadata)
    
    async def search_similar_documents(
        self,
        document_id: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Find documents similar to the given document."""
        
        # Get chunks from the source document
        source_chunks = await self.get_document_chunks(document_id)
        
        if not source_chunks:
            return []
        
        # Use the first few chunks as query
        query_text = " ".join([
            chunk['text'] for chunk in source_chunks[:3]
        ])[:1000]  # Limit query length
        
        # Search for similar content from other documents
        results = await self.search(
            query=query_text,
            limit=limit * 2,  # Get more results to filter
            document_filter={"document_id": {"$ne": document_id}}  # Exclude source doc
        )
        
        # Group by document_id and score
        doc_scores = {}
        for result in results:
            doc_id = result['metadata']['document_id']
            if doc_id not in doc_scores:
                doc_scores[doc_id] = []
            doc_scores[doc_id].append(result['score'])
        
        # Calculate average scores and return top documents
        similar_docs = []
        for doc_id, scores in doc_scores.items():
            avg_score = sum(scores) / len(scores)
            similar_docs.append({
                'document_id': doc_id,
                'similarity_score': avg_score,
                'matching_chunks': len(scores)
            })
        
        # Sort by similarity and return top results
        similar_docs.sort(key=lambda x: x['similarity_score'], reverse=True)
        return similar_docs[:limit]
    
    async def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the RAG collection."""
        
        # Get collection info
        collection_info = self.collection.get()
        
        total_chunks = len(collection_info['ids'])
        
        # Count documents
        document_ids = set()
        for metadata in collection_info['metadatas']:
            if 'document_id' in metadata:
                document_ids.add(metadata['document_id'])
        
        # Calculate average chunk length
        total_length = sum(
            len(doc) for doc in collection_info['documents']
        )
        avg_chunk_length = total_length / total_chunks if total_chunks > 0 else 0
        
        return {
            'total_chunks': total_chunks,
            'unique_documents': len(document_ids),
            'average_chunk_length': round(avg_chunk_length, 2),
            'total_text_length': total_length,
            'collection_name': settings.vector_db_collection,
            'chunk_size': settings.chunk_size,
            'chunk_overlap': settings.chunk_overlap
        }
    
    async def search_by_semantic_similarity(
        self,
        concepts: List[str],
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Search for chunks that match semantic concepts."""
        
        # Combine concepts into a search query
        query = " OR ".join(concepts)
        
        results = await self.search(
            query=query,
            limit=limit
        )
        
        # Filter and rank by concept relevance
        concept_results = []
        for result in results:
            text_lower = result['text'].lower()
            matched_concepts = [
                concept for concept in concepts 
                if any(word in text_lower for word in concept.lower().split())
            ]
            
            if matched_concepts:
                result['matched_concepts'] = matched_concepts
                result['concept_match_score'] = len(matched_concepts) / len(concepts)
                concept_results.append(result)
        
        # Sort by combination of similarity and concept matching
        concept_results.sort(
            key=lambda x: (x['concept_match_score'] * 0.3 + x['score'] * 0.7),
            reverse=True
        )
        
        return concept_results
    
    async def clear_collection(self) -> None:
        """Clear all data from the collection (use with caution)."""
        logger.warning("Clearing all data from RAG collection")
        
        # Get all IDs and delete them
        all_data = self.collection.get()
        if all_data['ids']:
            self.collection.delete(ids=all_data['ids'])
            logger.info(f"Cleared {len(all_data['ids'])} items from collection")
        else:
            logger.info("Collection was already empty")
    
    async def backup_collection(self, backup_path: str) -> None:
        """Create a backup of the collection data."""
        import json
        
        logger.info(f"Creating backup of collection to {backup_path}")
        
        # Get all data
        all_data = self.collection.get(include=["documents", "metadatas"])
        
        backup_data = {
            'collection_name': settings.vector_db_collection,
            'chunk_size': settings.chunk_size,
            'chunk_overlap': settings.chunk_overlap,
            'data': {
                'ids': all_data['ids'],
                'documents': all_data['documents'],
                'metadatas': all_data['metadatas']
            }
        }
        
        with open(backup_path, 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        logger.info(f"Backup completed: {len(all_data['ids'])} items saved")