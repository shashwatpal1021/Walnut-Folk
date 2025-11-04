import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

# Initialize Celery
celery_app = Celery(
    'walnut_tasks',
    broker=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
    include=['app.tasks.transaction_tasks']
)

# Configure Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    task_soft_time_limit=270,  # 4.5 minutes
    worker_prefetch_multiplier=1,  # Process one task at a time
    task_acks_late=True,  # Don't ack until task is complete
    task_reject_on_worker_lost=True,  # Requeue task if worker dies
)
