"""
Celery Tasks for Asynchronous Document Processing
Handles long-running financial document analysis tasks
"""

import os
import time
from datetime import datetime
from typing import Dict, Any
from celery import Task
from .celery_config import celery_app
from crewai import Crew, Process

# Import after Celery to avoid circular imports
from app.agents_fixed import financial_analyst
from app.task_fixed import analyze_financial_document


class CallbackTask(Task):
    """Base task with callback support"""
    
    def on_success(self, retval, task_id, args, kwargs):
        """Success callback - save to database"""
        from .database import save_analysis_result
        try:
            save_analysis_result(task_id, retval, 'SUCCESS')
        except Exception as e:
            print(f"Error saving result to database: {e}")
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Failure callback - log error"""
        from .database import save_analysis_result
        try:
            save_analysis_result(task_id, str(exc), 'FAILURE')
        except Exception as e:
            print(f"Error saving failure to database: {e}")


@celery_app.task(
    base=CallbackTask,
    bind=True,
    name='bonus.celery_tasks.analyze_document_task'
)
def analyze_document_task(self, file_path: str, query: str, user_id: str = None) -> Dict[str, Any]:
    """
    Asynchronous task to analyze a financial document
    
    Args:
        self: Task instance (bound)
        file_path: Path to the PDF file
        query: Analysis query from user
        user_id: Optional user ID for tracking
        
    Returns:
        dict: Analysis results
    """
    try:
        # Update task state to PROCESSING
        self.update_state(
            state='PROCESSING',
            meta={
                'current': 0,
                'total': 100,
                'status': 'Starting document analysis...'
            }
        )
        
        # Verify file exists
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Update progress
        self.update_state(
            state='PROCESSING',
            meta={
                'current': 20,
                'total': 100,
                'status': 'Initializing AI agents...'
            }
        )
        
        # Create and run the crew
        financial_crew = Crew(
            agents=[financial_analyst],
            tasks=[analyze_financial_document],
            process=Process.sequential,
            verbose=True
        )
        
        self.update_state(
            state='PROCESSING',
            meta={
                'current': 40,
                'total': 100,
                'status': 'Analyzing document...'
            }
        )
        
        start_time = time.time()
        
        # Execute analysis
        result = financial_crew.kickoff(inputs={
            'query': query,
            'file_path': file_path
        })
        
        processing_time = time.time() - start_time
        
        self.update_state(
            state='PROCESSING',
            meta={
                'current': 90,
                'total': 100,
                'status': 'Finalizing results...'
            }
        )
        
        # Prepare response
        response = {
            'status': 'success',
            'task_id': self.request.id,
            'query': query,
            'analysis': str(result),
            'file_path': file_path,
            'user_id': user_id,
            'processing_time_seconds': round(processing_time, 2),
            'completed_at': datetime.utcnow().isoformat()
        }
        
        return response
        
    except Exception as e:
        # Log error and re-raise
        error_msg = f"Error analyzing document: {str(e)}"
        self.update_state(
            state='FAILURE',
            meta={'error': error_msg}
        )
        raise


@celery_app.task(name='bonus.celery_tasks.batch_analyze_task')
def batch_analyze_task(file_paths: list, queries: list, user_id: str = None) -> Dict[str, Any]:
    """
    Process multiple documents in batch
    
    Args:
        file_paths: List of file paths to analyze
        queries: List of queries (one per file)
        user_id: Optional user ID
        
    Returns:
        dict: Batch processing results
    """
    results = []
    
    for i, (file_path, query) in enumerate(zip(file_paths, queries)):
        try:
            # Submit individual task
            task = analyze_document_task.apply_async(
                args=[file_path, query, user_id],
                queue='financial_analysis'
            )
            
            results.append({
                'file_path': file_path,
                'task_id': task.id,
                'status': 'submitted'
            })
            
        except Exception as e:
            results.append({
                'file_path': file_path,
                'error': str(e),
                'status': 'failed'
            })
    
    return {
        'batch_id': user_id,
        'total_documents': len(file_paths),
        'submitted': len([r for r in results if r.get('status') == 'submitted']),
        'failed': len([r for r in results if r.get('status') == 'failed']),
        'results': results
    }


@celery_app.task(name='bonus.celery_tasks.cleanup_old_results')
def cleanup_old_results():
    """
    Periodic task to clean up old analysis results
    Runs daily via Celery Beat
    """
    from .database import cleanup_old_analyses
    try:
        deleted_count = cleanup_old_analyses(days=30)
        return {
            'status': 'success',
            'deleted_count': deleted_count,
            'timestamp': datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }


@celery_app.task(name='bonus.celery_tasks.health_check')
def health_check():
    """Simple health check task"""
    return {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'worker': 'financial_analyzer'
    }
