import asyncio
from datetime import datetime
from .database import supabase
from .models import TransactionWebhook, TransactionStatus

class TransactionService:
    @staticmethod
    async def process_transaction(transaction: TransactionWebhook) -> None:
        # Check if transaction already exists
        result = supabase.table('transactions').select('*').eq('transaction_id', transaction.transaction_id).execute()
        
        if len(result.data) > 0:
            return  # Transaction already processed
        
        # Create initial transaction record
        transaction_data = {
            'transaction_id': transaction.transaction_id,
            'source_account': transaction.source_account,
            'destination_account': transaction.destination_account,
            'amount': transaction.amount,
            'currency': transaction.currency,
            'status': 'PROCESSING',
            'created_at': datetime.utcnow().isoformat(),
            'processed_at': None
        }
        
        supabase.table('transactions').insert(transaction_data).execute()
        
        # Simulate processing delay (30 seconds)
        await asyncio.sleep(30)
        
        # Update transaction status
        supabase.table('transactions').update({
            'status': 'PROCESSED',
            'processed_at': datetime.utcnow().isoformat()
        }).eq('transaction_id', transaction.transaction_id).execute()

    @staticmethod
    def get_transaction(transaction_id: str) -> TransactionStatus:
        result = supabase.table('transactions').select('*').eq('transaction_id', transaction_id).execute()
        
        if not result.data:
            return None
            
        transaction = result.data[0]
        return TransactionStatus(**transaction)