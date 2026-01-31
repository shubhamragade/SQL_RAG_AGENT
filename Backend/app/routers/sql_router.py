from fastapi import APIRouter, HTTPException
from app.agents import sql_agent
from app.database import db_manager
from app.schemas import SchemaResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sql", tags=["SQL"])


@router.get("/schema", response_model=SchemaResponse)
async def get_schema():
    """
    Get database schema information.
    
    Returns all tables and their columns with data types.
    """
    try:
        schema = db_manager.get_schema_info()
        return SchemaResponse(tables=schema)
    except Exception as e:
        logger.error(f"Error fetching schema: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def check_database_health():
    """Check database connectivity."""
    try:
        # Simple query to test connection
        result = db_manager.execute_query("SELECT 1 as health_check")
        return {
            "success": True,
            "message": "Database connection healthy",
            "result": result
        }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"Database unavailable: {str(e)}"
        )
