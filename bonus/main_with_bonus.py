"""
Enhanced FastAPI Application with Celery Queue Workers and Database Integration
Supports concurrent request processing and persistent storage
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends, Header, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
import uuid
import hashlib
import time
from typing import Optional

from crewai import Crew, Process
from app.agents_fixed import financial_analyst
from app.task_fixed import analyze_financial_document

# Import database and Celery components
from .database import (
    get_db, create_document, create_analysis, get_analysis_by_task_id,
    get_user_by_api_key, get_user_analyses, log_api_usage, init_db
)
from .celery_tasks import analyze_document_task
from .celery_config import get_task_status

app = FastAPI(
    title="Financial Document Analyzer",
    description="AI-powered financial document analysis with queue processing and database storage",
    version="2.0.0"
)


# Dependency for API authentication
async def get_current_user(
    x_api_key: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Authenticate user via API key"""
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key required")
    
    user = get_user_by_api_key(db, x_api_key)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    return user


def calculate_file_hash(file_content: bytes) -> str:
    """Calculate SHA-256 hash of file content"""
    return hashlib.sha256(file_content).hexdigest()


def run_crew_sync(query: str, file_path: str = "data/sample.pdf"):
    """Synchronous crew execution (for immediate processing)"""
    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_financial_document],
        process=Process.sequential,
    )
    
    result = financial_crew.kickoff(inputs={'query': query, 'file_path': file_path})
    return result


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    try:
        init_db()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Financial Document Analyzer API v2.0",
        "features": ["Queue Processing", "Database Storage", "Concurrent Requests"],
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "api": "healthy",
        "database": "connected",
        "queue": "active",
        "timestamp": time.time()
    }


@app.post("/analyze")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    async_processing: bool = Form(default=True),
    background_tasks: BackgroundTasks = None,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Analyze financial document with async processing support
    
    Args:
        file: PDF file to analyze
        query: Analysis query
        async_processing: If True, use Celery queue; if False, process immediately
        current_user: Authenticated user (from API key)
        db: Database session
        
    Returns:
        If async: task_id for checking status later
        If sync: complete analysis results
    """
    
    request_start = time.time()
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Read and save uploaded file
        content = await file.read()
        file_size = len(content)
        file_hash = calculate_file_hash(content)
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Validate query
        if not query or query.strip() == "":
            query = "Analyze this financial document for investment insights"
        
        # Create document record in database
        document = create_document(
            db=db,
            user_id=current_user.id,
            filename=f"financial_document_{file_id}.pdf",
            original_filename=file.filename,
            file_path=file_path,
            file_size=file_size,
            file_hash=file_hash,
            mime_type=file.content_type or "application/pdf"
        )
        
        if async_processing:
            # Async processing with Celery
            task = analyze_document_task.apply_async(
                args=[file_path, query.strip(), str(current_user.id)],
                queue='financial_analysis'
            )
            
            # Create analysis record
            analysis = create_analysis(
                db=db,
                user_id=current_user.id,
                document_id=document.id,
                task_id=task.id,
                query=query.strip()
            )
            
            response_time = (time.time() - request_start) * 1000
            
            # Log API usage
            log_api_usage(
                db=db,
                user_id=current_user.id,
                endpoint="/analyze",
                method="POST",
                status_code=202,
                response_time=response_time
            )
            
            return JSONResponse(
                status_code=202,
                content={
                    "status": "accepted",
                    "message": "Analysis started",
                    "task_id": task.id,
                    "document_id": str(document.id),
                    "check_status_url": f"/status/{task.id}",
                    "query": query,
                    "file_processed": file.filename,
                    "async": True
                }
            )
        
        else:
            # Synchronous processing
            result = run_crew_sync(query=query.strip(), file_path=file_path)
            
            processing_time = time.time() - request_start
            response_time = processing_time * 1000
            
            # Create and complete analysis record
            task_id = f"sync_{file_id}"
            analysis = create_analysis(
                db=db,
                user_id=current_user.id,
                document_id=document.id,
                task_id=task_id,
                query=query.strip()
            )
            
            from .database import update_analysis_status
            update_analysis_status(
                db=db,
                task_id=task_id,
                status='SUCCESS',
                result=str(result),
                processing_time=processing_time
            )
            
            # Log API usage
            log_api_usage(
                db=db,
                user_id=current_user.id,
                endpoint="/analyze",
                method="POST",
                status_code=200,
                response_time=response_time
            )
            
            return {
                "status": "success",
                "task_id": task_id,
                "document_id": str(document.id),
                "query": query,
                "analysis": str(result),
                "file_processed": file.filename,
                "processing_time_seconds": round(processing_time, 2),
                "async": False
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
    
    finally:
        # Clean up uploaded file only for async processing
        if async_processing and os.path.exists(file_path):
            # Don't delete - Celery task needs it
            pass
        elif not async_processing and os.path.exists(file_path):
            # Delete after sync processing
            try:
                os.remove(file_path)
            except:
                pass


@app.get("/status/{task_id}")
async def get_task_status_endpoint(
    task_id: str,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the status of an analysis task
    
    Args:
        task_id: Celery task ID from /analyze endpoint
        
    Returns:
        Task status and results if complete
    """
    
    # Check if user owns this task
    analysis = get_analysis_by_task_id(db, task_id)
    if not analysis or analysis.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Get status from Celery
    status = get_task_status(task_id)
    
    # Add database info
    status['query'] = analysis.query
    status['created_at'] = analysis.created_at.isoformat()
    status['document_id'] = str(analysis.document_id) if analysis.document_id else None
    
    return status


@app.get("/history")
async def get_analysis_history(
    limit: int = 10,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's analysis history
    
    Args:
        limit: Number of recent analyses to return (max 50)
        
    Returns:
        List of recent analyses
    """
    
    limit = min(limit, 50)  # Cap at 50
    
    analyses = get_user_analyses(db, current_user.id, limit)
    
    return {
        "user_id": str(current_user.id),
        "total_returned": len(analyses),
        "analyses": [
            {
                "task_id": a.task_id,
                "document_id": str(a.document_id) if a.document_id else None,
                "query": a.query,
                "status": a.status,
                "created_at": a.created_at.isoformat(),
                "completed_at": a.completed_at.isoformat() if a.completed_at else None,
                "processing_time_seconds": a.processing_time_seconds
            }
            for a in analyses
        ]
    }


@app.get("/result/{task_id}")
async def get_analysis_result(
    task_id: str,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get complete analysis result by task ID
    
    Args:
        task_id: Task ID from previous analysis
        
    Returns:
        Complete analysis results
    """
    
    analysis = get_analysis_by_task_id(db, task_id)
    
    if not analysis or analysis.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if analysis.status != 'SUCCESS':
        return {
            "status": analysis.status,
            "message": "Analysis not completed or failed",
            "error": analysis.error_message
        }
    
    return {
        "task_id": analysis.task_id,
        "document_id": str(analysis.document_id),
        "query": analysis.query,
        "analysis": analysis.analysis_result,
        "status": analysis.status,
        "processing_time_seconds": analysis.processing_time_seconds,
        "created_at": analysis.created_at.isoformat(),
        "completed_at": analysis.completed_at.isoformat()
    }


@app.post("/batch")
async def batch_analyze(
    files: list[UploadFile] = File(...),
    queries: list[str] = Form(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Submit multiple documents for batch analysis
    
    Args:
        files: List of PDF files
        queries: List of queries (one per file)
        
    Returns:
        Batch submission confirmation with task IDs
    """
    
    if len(files) != len(queries):
        raise HTTPException(
            status_code=400,
            detail="Number of files must match number of queries"
        )
    
    if len(files) > 10:
        raise HTTPException(
            status_code=400,
            detail="Maximum 10 files per batch"
        )
    
    from .celery_tasks import batch_analyze_task
    
    # Save all files first
    file_paths = []
    for i, file in enumerate(files):
        file_id = str(uuid.uuid4())
        file_path = f"data/batch_{file_id}.pdf"
        
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        file_paths.append(file_path)
    
    # Submit batch task
    task = batch_analyze_task.apply_async(
        args=[file_paths, queries, str(current_user.id)],
        queue='batch_processing'
    )
    
    return {
        "status": "batch_submitted",
        "batch_task_id": task.id,
        "total_documents": len(files),
        "check_status_url": f"/status/{task.id}"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
