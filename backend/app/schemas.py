"""Strict Pydantic v2 request schemas for the FastAPI backend."""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    conversation_id: Optional[str] = Field(default=None, max_length=64)
    level: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    category: Optional[str] = Field(default=None, max_length=80)


class CodeAnalyzeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=8000)


class FeedbackRequest(BaseModel):
    conversation_id: Optional[str] = Field(default=None, max_length=64)
    source_id: Optional[str] = Field(default=None, max_length=32)
    question: str = Field(min_length=1, max_length=2000)
    helpful: bool
    reason: Optional[str] = Field(default=None, max_length=500)
