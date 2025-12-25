# What we're doing: Defining what data format the API accepts/returns
# SnippetCreate = What data users send when creating
# SnippetResponse = What data API returns
# Pydantic validates everything automatically!

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# File Schemas
class SnippetFileCreate(BaseModel):
    filename: str = Field(..., max_length=255)
    content: str
    language: str

class SnippetFileResponse(BaseModel):
    id: str
    filename: str
    content: str
    language: str
    size_bytes: int
    
    class Config:
        from_attributes = True

# Snippet Schemas
class SnippetCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    language: str
    visibility: str = "public"
    files: List[SnippetFileCreate]
    commit_message: str = Field(default="Initial commit", max_length=500)

class SnippetResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    language: str
    visibility: str
    user_id: str
    stars_count: int
    forks_count: int
    views_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class SnippetDetailResponse(SnippetResponse):
    files: List[SnippetFileResponse]
    current_version: int