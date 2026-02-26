"""
Celery Configuration for Async Task Processing
Handles concurrent document analysis requests using Redis as message broker
"""

import os
from celery import Celery
from celery.result import AsyncResult
from dotenv import load_dotenv

load_dotenv()

# Initialize Celery app
celery_app = Celery(
    'financial_analyzer',
    broker=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0')
)

# Celery Configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,  # 30 minutes max
    task_soft_time_limit=1500,  # 25 minutes soft limit
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    result_expires=3600,  # Results expire after 1 hour
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

# Task routing
celery_app.conf.task_routes = {
    'bonus.celery_tasks.analyze_document_task': {'queue': 'financial_analysis'},
    'bonus.celery_tasks.batch_analyze_task': {'queue': 'batch_processing'},
}

# Periodic tasks (optional - for scheduled analysis)
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'cleanup-old-results': {
        'task': 'bonus.celery_tasks.cleanup_old_results',
        'schedule': crontab(hour=2, minute=0),  # Run daily at 2 AM
    },
}

def get_task_status(task_id: str) -> dict:
    """
    Get the status of a Celery task
    
    Args:
        task_id: The Celery task ID
        
    Returns:
        dict: Task status information
    """
    task_result = AsyncResult(task_id, app=celery_app)
    
    return {
        'task_id': task_id,
        'state': task_result.state,
        'current': task_result.info.get('current', 0) if isinstance(task_result.info, dict) else 0,
        'total': task_result.info.get('total', 1) if isinstance(task_result.info, dict) else 1,
        'status': str(task_result.info) if not isinstance(task_result.info, dict) else task_result.info.get('status', ''),
        'result': task_result.result if task_result.state == 'SUCCESS' else None,
        'error': str(task_result.info) if task_result.state == 'FAILURE' else None
    }

if __name__ == '__main__':
    celery_app.start()

# Import tasks so Celery registers them
import bonus.celery_tasks