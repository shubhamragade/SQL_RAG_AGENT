# Make routers module a package
from app.routers.query_router import router as query_router
from app.routers.rag_router import router as rag_router
from app.routers.sql_router import router as sql_router

__all__ = ['query_router', 'rag_router', 'sql_router']
