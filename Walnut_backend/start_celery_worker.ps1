# Start Celery worker
$env:PYTHONPATH="$PWD"
celery -A app.celery_app worker --loglevel=info --concurrency=4
