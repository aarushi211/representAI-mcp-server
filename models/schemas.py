"""
Pydantic models for request/response schemas.
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class WebhookResponse(BaseModel):
    """Response model for webhook processing."""
    success: bool
    message: str
    request_id: Optional[str] = None
    analysis_id: Optional[str] = None


class ReportResponse(BaseModel):
    """Response model for report generation."""
    success: bool
    total_entries: int
    sentiment_summary: Dict[str, int]
    issue_categories: Dict[str, int]
    location_summary: Dict[str, int]
    generated_at: datetime
    entries: List[Dict[str, Any]]


class AnalysisResult(BaseModel):
    """Model for Gemini analysis results."""
    location: Optional[str] = None
    issue_specifics: Optional[str] = None
    sentiment: str = Field(..., description="positive, negative, or neutral")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    confidence_score: Optional[float] = None
    key_insights: List[str] = Field(default_factory=list)


class StoredDocument(BaseModel):
    """Model for documents stored in Firebase."""
    request_id: str
    timestamp: datetime
    original_data: Dict[str, Any]
    analysis_result: AnalysisResult
    processing_status: str = "completed"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class GeminiRequest(BaseModel):
    """Model for Gemini API requests."""
    content: str
    model: str = "gemini-pro"
    temperature: float = 0.7
    max_tokens: Optional[int] = None


class GeminiResponse(BaseModel):
    """Model for Gemini API responses."""
    text: str
    usage: Optional[Dict[str, Any]] = None
    model: Optional[str] = None
