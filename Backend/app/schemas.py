from enum import Enum
from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field


class OutputFormat(str, Enum):
    """Supported output formats for query responses."""
    TEXT = "text"
    TABLE = "table"
    CHART = "chart"


class ChartType(str, Enum):
    """Supported chart types."""
    BAR = "bar"
    LINE = "line"
    PIE = "pie"


class QueryRequest(BaseModel):
    """Request model for unified query endpoint."""
    query: str = Field(..., min_length=1, description="User query text")
    output_format: Optional[OutputFormat] = Field(
        None,
        description="Preferred output format (auto-detected if not specified)"
    )


class ChartData(BaseModel):
    """Data structure for chart responses."""
    type: ChartType
    labels: List[str]
    datasets: List[Dict[str, Any]]
    title: Optional[str] = None


class QueryResponse(BaseModel):
    """Response model for unified query endpoint."""
    success: bool
    agent_type: str = Field(..., description="Agent that handled the query: 'rag' or 'sql'")
    output_format: OutputFormat
    data: Union[str, List[Dict[str, Any]], ChartData]
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Additional metadata like sources, SQL query, etc."
    )
    error: Optional[str] = None


class DocumentUpload(BaseModel):
    """Model for document upload metadata."""
    filename: str
    content_type: str
    size: int


class DocumentIngestResponse(BaseModel):
    """Response model for document ingestion."""
    success: bool
    filename: str
    chunks_created: int
    message: str
    error: Optional[str] = None


class SchemaResponse(BaseModel):
    """Response model for database schema information."""
    tables: Dict[str, List[Dict[str, Any]]]
