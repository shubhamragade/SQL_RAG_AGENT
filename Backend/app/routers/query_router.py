from fastapi import APIRouter, HTTPException
from app.agents import rag_agent, sql_agent
from app.schemas import QueryRequest, QueryResponse, OutputFormat
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Query"])


def route_query(query: str) -> str:
    """
    Determine which agent should handle the query.
    
    Args:
        query: User's query text
        
    Returns:
        Agent type: 'rag' or 'sql'
    """
    query_lower = query.lower()
    
    # SQL keywords and phrases
    sql_keywords = [
        'database', 'table', 'sql', 'query', 'select', 'mysql', 'dataset',
        'show me data', 'list all', 'count', 'sum', 'average',
        'how many', 'total', 'users', 'products', 'orders',
        'sales', 'revenue', 'rows', 'columns', 'schema',
        'duplicate', 'unique', 'distinct', 'find', 'search',
        # Known databases and context keywords
        'banking', 'banking_case', 'ai_tooling', 'finance',
        'work on', 'switch to', 'use database', 'change to'
    ]
    
    # RAG keywords and phrases
    rag_keywords = [
        'document', 'file', 'text', 'explain', 'what does',
        'according to', 'based on the document', 'summarize',
        'tell me about', 'describe'
    ]
    
    # Count keyword matches
    sql_score = sum(1 for keyword in sql_keywords if keyword in query_lower)
    rag_score = sum(1 for keyword in rag_keywords if keyword in query_lower)
    
    # Decision logic
    if sql_score > rag_score:
        return 'sql'
    elif rag_score > sql_score:
        return 'rag'
    else:
        # Default to RAG for general questions
        return 'rag'


@router.post("/query", response_model=QueryResponse)
async def unified_query(request: QueryRequest):
    """
    Unified query endpoint that routes to appropriate agent.
    
    The system automatically determines whether to use the RAG agent
    (for document-based questions) or SQL agent (for database queries).
    """
    try:
        # Route to appropriate agent
        agent_type = route_query(request.query)
        
        logger.info(f"Routing query to {agent_type} agent: {request.query[:50]}...")
        
        if agent_type == 'sql':
            # SQL Agent
            success, data, output_format, metadata = sql_agent.query(
                request.query,
                request.output_format
            )
            
            if not success:
                return QueryResponse(
                    success=False,
                    agent_type='sql',
                    output_format=OutputFormat.TEXT,
                    data=data,
                    error=data if isinstance(data, str) else "Query failed"
                )
            
            return QueryResponse(
                success=True,
                agent_type='sql',
                output_format=output_format,
                data=data,
                metadata=metadata
            )
        
        else:
            # RAG Agent
            success, answer, metadata = rag_agent.query(request.query)
            
            if not success:
                return QueryResponse(
                    success=False,
                    agent_type='rag',
                    output_format=OutputFormat.TEXT,
                    data=answer,
                    error=answer
                )
            
            return QueryResponse(
                success=True,
                agent_type='rag',
                output_format=OutputFormat.TEXT,
                data=answer,
                metadata=metadata
            )
    
    except Exception as e:
        logger.error(f"Query processing error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """API health check endpoint."""
    return {
        "status": "healthy",
        "agents": {
            "rag": "available",
            "sql": "available"
        }
    }
