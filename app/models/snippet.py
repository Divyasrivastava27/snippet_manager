from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

from app.database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Snippet(Base):
    __tablename__ = "snippets"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    language = Column(String(50), nullable=False)
    visibility = Column(String(20), default="public")
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    
    stars_count = Column(Integer, default=0)
    forks_count = Column(Integer, default=0)
    views_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="snippets")
    versions = relationship("SnippetVersion", back_populates="snippet", cascade="all, delete-orphan")

    # Relationships - UPDATE THIS SECTION
    # owner = relationship("User", back_populates="snippets")
    # versions = relationship("SnippetVersion", back_populates="snippet", cascade="all, delete-orphan")

     # ADD THIS LINE:
    # stars_relationship = relationship("SnippetStar", back_populates="snippet", cascade="all, delete-orphan")

class SnippetVersion(Base):
    __tablename__ = "snippet_versions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    snippet_id = Column(String, ForeignKey("snippets.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    commit_message = Column(String(500))
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    snippet = relationship("Snippet", back_populates="versions")
    files = relationship("SnippetFile", back_populates="version", cascade="all, delete-orphan")


class SnippetFile(Base):
    __tablename__ = "snippet_files"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    version_id = Column(String, ForeignKey("snippet_versions.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    language = Column(String(50))
    size_bytes = Column(Integer)
    
    version = relationship("SnippetVersion", back_populates="files")

# class SnippetStar(Base):
#     __tablename__ = "snippet_stars"
    
#     snippet_id = Column(String, ForeignKey("snippets.id"), primary_key=True)
#     user_id = Column(String, ForeignKey("users.id"), primary_key=True)
#     created_at = Column(DateTime, default=datetime.utcnow)
    
#     # Relationships
#     snippet = relationship("Snippet", backref="stars")
#     user = relationship("User")

class SnippetStar(Base):
    __tablename__ = "snippet_stars"
    
    snippet_id = Column(String, ForeignKey("snippets.id"), primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)