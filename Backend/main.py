from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import db_manager
from app.routers import query_router, rag_router, sql_router
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title="AI Data Tooling API",
    description="MVP for RAG and SQL agents with unified query interface",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(query_router)
app.include_router(rag_router)
app.include_router(sql_router)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting AI Data Tooling API...")
    
    # Initialize database connection pool
    try:
        db_manager.initialize()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        logger.warning("API will start but database features may not work")
    
    logger.info(f"API running on {settings.api_host}:{settings.api_port}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down AI Data Tooling API...")
    db_manager.close()
    logger.info("Database connections closed")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "AI Data Tooling API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "agents": {
            "rag": "Document-based Q&A using FAISS",
            "sql": "Database queries with LLM-powered SQL generation"
        },
        "endpoints": {
            "unified_query": "/api/query",
            "rag_ingest": "/api/rag/ingest",
            "sql_schema": "/api/sql/schema"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.environment == "development"
    )
