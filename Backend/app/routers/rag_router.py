from fastapi import APIRouter, UploadFile, File, HTTPException
from app.agents import rag_agent
from app.schemas import DocumentIngestResponse
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/rag", tags=["RAG"])


@router.post("/ingest", response_model=DocumentIngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """
    Upload and ingest a document into the RAG system.
    
    Supports: PDF, TXT, DOCX files
    """
    # Validate file type
    allowed_extensions = {'.pdf', '.txt', '.docx'}
    file_extension = file.filename[file.filename.rfind('.'):].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # Create a file-like object
        from io import BytesIO
        file_obj = BytesIO(content)
        
        # Ingest document
        success, message, chunks_created = rag_agent.ingest_document(
            file.filename,
            file_obj
        )
        
        if not success:
            return DocumentIngestResponse(
                success=False,
                filename=file.filename,
                chunks_created=0,
                message="",
                error=message
            )
        
        return DocumentIngestResponse(
            success=True,
            filename=file.filename,
            chunks_created=chunks_created,
            message=message
        )
        
    except Exception as e:
        logger.error(f"Error ingesting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents():
    """List all ingested documents (metadata only)."""
    # This is a simple implementation
    # In production, you'd store document metadata in a database
    return {
        "success": True,
        "message": "Document listing not yet implemented",
        "documents": []
    }
