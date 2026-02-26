"""
Database Models and Connection
PostgreSQL database for storing users, documents, and analysis results
"""

import os
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from dotenv import load_dotenv

load_dotenv()

# Database configuration
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://postgres:postgres@localhost:5432/financial_analyzer'
)

# Create engine
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
    echo=False  # Set to True for SQL logging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


# Database Models

class User(Base):
    """User model for authentication and tracking"""
    __tablename__ = 'users'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(255))
    api_key = Column(String(255), unique=True)  # For API authentication
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    is_active = Column(Integer, default=1)
    
    # Relationships
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    analyses = relationship("Analysis", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username}>"


class Document(Base):
    """Document model for tracking uploaded files"""
    __tablename__ = 'documents'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer)
    file_hash = Column(String(64), index=True)  # SHA-256 hash for deduplication
    mime_type = Column(String(100))
    upload_date = Column(DateTime, default=datetime.utcnow, index=True)
    is_deleted = Column(Integer, default=0)
    
    # Relationships
    user = relationship("User", back_populates="documents")
    analyses = relationship("Analysis", back_populates="document")
    
    # Indexes
    __table_args__ = (
        Index('idx_user_upload', 'user_id', 'upload_date'),
    )
    
    def __repr__(self):
        return f"<Document {self.filename}>"


class Analysis(Base):
    """Analysis model for storing analysis results"""
    __tablename__ = 'analyses'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    task_id = Column(String(255), unique=True, index=True)  # Celery task ID
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'))
    
    # Query and results
    query = Column(Text, nullable=False)
    analysis_result = Column(Text)  # Main analysis text
    analysis_data = Column(JSONB)  # Structured analysis data
    
    # Metadata
    status = Column(String(50), default='PENDING', index=True)  # PENDING, PROCESSING, SUCCESS, FAILURE
    processing_time_seconds = Column(Float)
    error_message = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    # AI Model info
    model_used = Column(String(100))
    model_version = Column(String(50))
    
    # Relationships
    user = relationship("User", back_populates="analyses")
    document = relationship("Document", back_populates="analyses")
    
    # Indexes
    __table_args__ = (
        Index('idx_user_status', 'user_id', 'status'),
        Index('idx_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Analysis {self.id} - {self.status}>"


class APIUsage(Base):
    """Track API usage for rate limiting and analytics"""
    __tablename__ = 'api_usage'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    endpoint = Column(String(255), nullable=False)
    method = Column(String(10))
    status_code = Column(Integer)
    response_time_ms = Column(Float)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_user_timestamp', 'user_id', 'timestamp'),
    )


# Database helper functions

def get_db() -> Session:
    """
    Get database session
    Use with context manager or remember to close
    """
    db = SessionLocal()
    try:
        return db
    except Exception as e:
        db.close()
        raise


def init_db():
    """Initialize database - create all tables"""
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")


def drop_db():
    """Drop all tables - USE WITH CAUTION"""
    Base.metadata.drop_all(bind=engine)
    print("All database tables dropped")


# CRUD Operations

def create_user(db: Session, email: str, username: str, full_name: str = None) -> User:
    """Create a new user"""
    user = User(
        email=email,
        username=username,
        full_name=full_name,
        api_key=str(uuid.uuid4())
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()


def get_user_by_api_key(db: Session, api_key: str) -> Optional[User]:
    """Get user by API key"""
    return db.query(User).filter(User.api_key == api_key).first()


def create_document(db: Session, user_id: uuid.UUID, filename: str, 
                   original_filename: str, file_path: str, file_size: int,
                   file_hash: str, mime_type: str) -> Document:
    """Create a new document record"""
    document = Document(
        user_id=user_id,
        filename=filename,
        original_filename=original_filename,
        file_path=file_path,
        file_size_bytes=file_size,
        file_hash=file_hash,
        mime_type=mime_type
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def create_analysis(db: Session, user_id: uuid.UUID, document_id: uuid.UUID,
                   task_id: str, query: str) -> Analysis:
    """Create a new analysis record"""
    analysis = Analysis(
        task_id=task_id,
        user_id=user_id,
        document_id=document_id,
        query=query,
        status='PENDING'
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return analysis


def update_analysis_status(db: Session, task_id: str, status: str,
                          result: str = None, error: str = None,
                          processing_time: float = None):
    """Update analysis status"""
    analysis = db.query(Analysis).filter(Analysis.task_id == task_id).first()
    if analysis:
        analysis.status = status
        if result:
            analysis.analysis_result = result
        if error:
            analysis.error_message = error
        if processing_time:
            analysis.processing_time_seconds = processing_time
        if status == 'PROCESSING' and not analysis.started_at:
            analysis.started_at = datetime.utcnow()
        if status in ['SUCCESS', 'FAILURE']:
            analysis.completed_at = datetime.utcnow()
        db.commit()


def get_user_analyses(db: Session, user_id: uuid.UUID, limit: int = 10) -> List[Analysis]:
    """Get user's recent analyses"""
    return db.query(Analysis).filter(
        Analysis.user_id == user_id
    ).order_by(Analysis.created_at.desc()).limit(limit).all()


def get_analysis_by_task_id(db: Session, task_id: str) -> Optional[Analysis]:
    """Get analysis by Celery task ID"""
    return db.query(Analysis).filter(Analysis.task_id == task_id).first()


def save_analysis_result(task_id: str, result: Any, status: str):
    """Save analysis result from Celery task"""
    db = SessionLocal()
    try:
        update_analysis_status(
            db, 
            task_id, 
            status,
            result=str(result) if status == 'SUCCESS' else None,
            error=str(result) if status == 'FAILURE' else None
        )
    finally:
        db.close()


def cleanup_old_analyses(days: int = 30) -> int:
    """Delete analyses older than specified days"""
    db = SessionLocal()
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        deleted = db.query(Analysis).filter(
            Analysis.created_at < cutoff_date,
            Analysis.status.in_(['SUCCESS', 'FAILURE'])
        ).delete()
        db.commit()
        return deleted
    finally:
        db.close()


def log_api_usage(db: Session, user_id: uuid.UUID, endpoint: str, 
                 method: str, status_code: int, response_time: float,
                 ip_address: str = None, user_agent: str = None):
    """Log API usage"""
    usage = APIUsage(
        user_id=user_id,
        endpoint=endpoint,
        method=method,
        status_code=status_code,
        response_time_ms=response_time,
        ip_address=ip_address,
        user_agent=user_agent
    )
    db.add(usage)
    db.commit()


if __name__ == '__main__':
    # Initialize database
    print("Initializing database...")
    init_db()
    print("Database initialized successfully!")
