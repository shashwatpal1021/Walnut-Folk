from datetime import datetime
from typing import Optional, Dict, Any
import logging
from supabase import create_client, Client
from dotenv import load_dotenv
import os
from ..models import TransactionWebhook, TransactionStatus
from ..celery_app import celery_app
from ..tasks.transaction_tasks import process_transaction_task

# Load environment variables
load_dotenv()

# Initialize Supabase client
supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE")
)

class TransactionService:
    """
    Service for handling transaction operations with Celery background processing.
    """
    
    async def process_transaction(self, transaction: TransactionWebhook) -> str:
        """
        Process a transaction by enqueuing it for background processing.
        Returns immediately with the transaction ID.
        """
        try:
            transaction_id = str(transaction.transaction_id)
            
            # Check if transaction already exists
            result = supabase.table('transactions').select('*').eq('transaction_id', transaction_id).execute()
            
            if result.data and len(result.data) > 0 and result.data[0].get('status') == 'PROCESSED':
                logging.info(f"Transaction {transaction_id} already processed")
                return transaction_id
            
            # Prepare transaction data for Celery task
            transaction_data = {
                'transaction_id': transaction_id,
                'source_account': transaction.source_account,
                'destination_account': transaction.destination_account,
                'amount': float(transaction.amount),
                'currency': transaction.currency,
                'status': 'PENDING',
                'created_at': datetime.utcnow().isoformat(),
                'processed_at': None
            }
            
            # Enqueue the task with Celery
            task = process_transaction_task.apply_async(
                args=[transaction_data],
                task_id=f'transaction_{transaction_id}'
            )
            
            logging.info(f"Enqueued transaction {transaction_id} with task ID: {task.id}")
            return transaction_id
            
        except Exception as e:
            logging.error(f"Error enqueuing transaction: {e}")
            raise

    def get_transaction(self, transaction_id: str) -> Optional[TransactionStatus]:
        """
        Retrieve a transaction by its ID.
        """
        try:
            result = supabase.table('transactions')\
                .select('*')\
                .eq('transaction_id', transaction_id)\
                .execute()
            
            if not result.data or len(result.data) == 0:
                return None
                
            transaction = result.data[0]
            return TransactionStatus(**transaction)
            
        except Exception as e:
            logging.error(f"Error getting transaction: {e}")
            raise
            
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        Get the status of a Celery task.
        """
        task = celery_app.AsyncResult(task_id)
        return {
            'task_id': task_id,
            'status': task.status,
            'result': task.result if task.ready() else None,
            'successful': task.successful(),
            'failed': task.failed()
        }

# Create a singleton instance
transaction_service = TransactionService()