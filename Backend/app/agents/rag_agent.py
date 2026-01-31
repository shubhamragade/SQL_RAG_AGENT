from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document as LangchainDocument
from app.llm_client import llm_client
from app.config import settings
from app.agents.document_processor import document_processor
from typing import List, Dict, Any, Tuple
from pathlib import Path
import logging
import pickle

logger = logging.getLogger(__name__)


class RAGAgent:
    """RAG Agent for document-based question answering using FAISS."""
    
    def __init__(self):
        self.embeddings = None
        self.vector_store = None
        self.index_path = Path(settings.faiss_index_path)
        self.documents_path = Path(settings.documents_path)
        self._embeddings_initialized = False
        
        # Create directories if they don't exist
        self.index_path.mkdir(parents=True, exist_ok=True)
        self.documents_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("RAG Agent initialized (embeddings will load on first use)")
    
    def _ensure_initialized(self):
        """Ensure embeddings are initialized (lazy loading)."""
        if not self._embeddings_initialized:
            self._init_embeddings()
            self._load_index()
            self._embeddings_initialized = True
    
    def _init_embeddings(self):
        """Initialize Azure OpenAI embeddings."""
        try:
            # Use the same deployment as the main model for embeddings
            # Azure OpenAI requires you to have a deployment specifically for embeddings
            self.embeddings = AzureOpenAIEmbeddings(
                azure_endpoint=settings.azure_openai_endpoint,
                api_key=settings.azure_openai_api_key,
                api_version=settings.azure_openai_api_version,
                azure_deployment=settings.azure_openai_deployment  # Use your GPT deployment for now
            )
            logger.info("Embeddings model initialized")
        except Exception as e:
            logger.warning(f"Could not initialize embeddings: {e}. RAG features will be limited.")
            # Create a fallback - we'll handle this in the ingest/query methods
            self.embeddings = None
    
    def _load_index(self):
        """Load existing FAISS index from disk."""
        index_file = self.index_path / "index.faiss"
        if index_file.exists():
            try:
                self.vector_store = FAISS.load_local(
                    str(self.index_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                logger.info("Loaded existing FAISS index")
            except Exception as e:
                logger.warning(f"Failed to load existing index: {e}")
                self.vector_store = None
    
    def _save_index(self):
        """Save FAISS index to disk."""
        if self.vector_store:
            self.vector_store.save_local(str(self.index_path))
            logger.info("FAISS index saved")
    
    def ingest_document(self, file_path: str, file_content=None) -> Tuple[bool, str, int]:
        """
        Ingest a document into the vector store.
        
        Args:
            file_path: Path to the document
            file_content: Optional file content stream
            
        Returns:
            Tuple of (success, message, chunks_created)
        """
        self._ensure_initialized()
        
        if self.embeddings is None:
            return False, "Embeddings service unavailable. Please check Azure OpenAI configuration.", 0
        
        try:
            # Process document into chunks
            chunks = document_processor.process_document(file_path, file_content)
            
            if not chunks:
                return False, "No content extracted from document", 0
            
            # Convert to LangChain documents
            documents = []
            for chunk in chunks:
                doc = LangchainDocument(
                    page_content=chunk["text"],
                    metadata=chunk.get("metadata", {})
                )
                documents.append(doc)
            
            # Add to vector store
            if self.vector_store is None:
                # Create new vector store
                self.vector_store = FAISS.from_documents(documents, self.embeddings)
                logger.info(f"Created new FAISS index with {len(documents)} documents")
            else:
                # Add to existing vector store
                self.vector_store.add_documents(documents)
                logger.info(f"Added {len(documents)} documents to existing index")
            
            # Save index
            self._save_index()
            
            return True, f"Successfully ingested {Path(file_path).name}", len(chunks)
            
        except Exception as e:
            logger.error(f"Error ingesting document: {e}")
            return False, f"Error: {str(e)}", 0
    
    def query(self, user_query: str, k: int = 4) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Answer question using RAG retrieval.
        
        Args:
            user_query: User's question
            k: Number of relevant chunks to retrieve
            
        Returns:
            Tuple of (success, answer, metadata)
        """
        self._ensure_initialized()
        
        try:
            if self.vector_store is None:
                return False, "No documents have been ingested yet. Please upload documents first.", {}
            
            # Retrieve relevant documents
            docs = self.vector_store.similarity_search(user_query, k=k)
            
            if not docs:
                return True, "I couldn't find relevant information in the documents to answer your question.", {}
            
            # Prepare context from retrieved documents
            context_parts = []
            sources = []
            for i, doc in enumerate(docs, 1):
                context_parts.append(f"[Document {i}]\n{doc.page_content}")
                if "filename" in doc.metadata:
                    sources.append(doc.metadata["filename"])
            
            context = "\n\n".join(context_parts)
            
            # Generate answer using LLM
            answer = self._generate_answer(user_query, context)
            
            # Prepare metadata
            metadata = {
                "sources": list(set(sources)),
                "chunks_used": len(docs),
                "context_length": len(context)
            }
            
            return True, answer, metadata
            
        except Exception as e:
            logger.error(f"RAG query error: {e}")
            return False, f"Error processing query: {str(e)}", {}
    
    def _generate_answer(self, question: str, context: str) -> str:
        """
        Generate answer using LLM with retrieved context.
        
        Args:
            question: User's question
            context: Retrieved document context
            
        Returns:
            Generated answer
        """
        system_prompt = """You are a helpful AI assistant that answers questions based on provided document context.

Instructions:
1. Answer the question using ONLY information from the provided context
2. If the context doesn't contain enough information, say so clearly
3. Be concise but comprehensive
4. Cite specific parts of the context when relevant
5. If asked for specific data or numbers, quote them exactly from the context

Context:
{context}"""

        messages = [
            {"role": "system", "content": system_prompt.format(context=context)},
            {"role": "user", "content": question}
        ]
        
        answer = llm_client.chat_completion(messages)
        return answer


# Global RAG agent instance
rag_agent = RAGAgent()
