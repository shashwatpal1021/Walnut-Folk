import logging
from datetime import datetime
from typing import Optional
from supabase import create_client
from dotenv import load_dotenv
import os
from ..celery_app import celery_app

# Load environment variables
load_dotenv()

# Initialize Supabase client
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE")
)

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_transaction_task(self, transaction_data: dict) -> None:
    """
    Celery task to process a transaction in the background.
    Implements retry logic for failed tasks.
    """
    try:
        transaction_id = transaction_data['transaction_id']
        
        # Check if transaction already exists
        result = supabase.table('transactions').select('*').eq('transaction_id', transaction_id).execute()
        
        if result.data and len(result.data) > 0 and result.data[0].get('status') == 'PROCESSED':
            logging.info(f"Transaction {transaction_id} already processed")
            return
        
        # Update status to PROCESSING if not already set
        if not result.data or len(result.data) == 0:
            transaction_data.update({
                'status': 'PROCESSING',
                'created_at': datetime.utcnow().isoformat(),
                'processed_at': None
            })
            supabase.table('transactions').upsert(transaction_data).execute()
        
        # Simulate external API call with 30-second delay
        import time
        time.sleep(30)
        
        # Update transaction status to PROCESSED
        update_data = {
            'status': 'PROCESSED',
            'processed_at': datetime.utcnow().isoformat()
        }
        supabase.table('transactions').update(update_data).eq('transaction_id', transaction_id).execute()
        logging.info(f"Successfully processed transaction: {transaction_id}")
        
    except Exception as exc:
        logging.error(f"Error processing transaction {transaction_id}: {exc}")
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (self.request.retries + 1))
