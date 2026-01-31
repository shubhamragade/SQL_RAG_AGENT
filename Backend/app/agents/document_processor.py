from typing import List, BinaryIO
from pathlib import Path
import logging
from pypdf import PdfReader
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process and chunk documents for RAG indexing."""
    
    SUPPORTED_EXTENSIONS = {'.pdf', '.txt', '.docx'}
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor.
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def extract_text(self, file_path: str, file_content: BinaryIO = None) -> str:
        """
        Extract text from document based on file type.
        
        Args:
            file_path: Path to file (used for extension detection)
            file_content: File content as binary stream
            
        Returns:
            Extracted text content
        """
        extension = Path(file_path).suffix.lower()
        
        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {extension}")
        
        try:
            if extension == '.pdf':
                return self._extract_pdf(file_content or file_path)
            elif extension == '.txt':
                if file_content:
                    return file_content.read().decode('utf-8')
                else:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        return f.read()
            elif extension == '.docx':
                return self._extract_docx(file_content or file_path)
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            raise
    
    def _extract_pdf(self, source) -> str:
        """Extract text from PDF file."""
        reader = PdfReader(source)
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n\n".join(text_parts)
    
    def _extract_docx(self, source) -> str:
        """Extract text from DOCX file."""
        doc = DocxDocument(source)
        return "\n\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text])
    
    def chunk_text(self, text: str, metadata: dict = None) -> List[dict]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            metadata: Optional metadata to attach to each chunk
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            # Calculate end position
            end = start + self.chunk_size
            
            # If not at the end, try to break at sentence boundary
            if end < text_length:
                # Look for sentence endings in the last 100 characters
                search_start = max(start, end - 100)
                sentence_end = max(
                    text.rfind('. ', search_start, end),
                    text.rfind('! ', search_start, end),
                    text.rfind('? ', search_start, end)
                )
                if sentence_end != -1:
                    end = sentence_end + 1
            
            # Extract chunk
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk_data = {
                    "text": chunk_text,
                    "chunk_index": len(chunks),
                    "start_char": start,
                    "end_char": end
                }
                
                # Add metadata if provided
                if metadata:
                    chunk_data["metadata"] = metadata
                
                chunks.append(chunk_data)
            
            # Move to next chunk with overlap
            start = end - self.chunk_overlap
        
        logger.info(f"Created {len(chunks)} chunks from {text_length} characters")
        return chunks
    
    def process_document(self, file_path: str, file_content: BinaryIO = None) -> List[dict]:
        """
        Process document: extract text and create chunks.
        
        Args:
            file_path: Path to file
            file_content: Optional file content stream
            
        Returns:
            List of text chunks with metadata
        """
        # Extract text
        text = self.extract_text(file_path, file_content)
        
        # Create metadata
        metadata = {
            "source": file_path,
            "filename": Path(file_path).name,
            "file_type": Path(file_path).suffix
        }
        
        # Chunk text
        chunks = self.chunk_text(text, metadata)
        
        return chunks


# Global document processor instance
document_processor = DocumentProcessor()
