from datetime import datetime
from fastapi import FastAPI, HTTPException, status, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.models import TransactionWebhook, WebhookAck, TransactionStatus
from app.services.transaction_service import transaction_service
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Walnut Transaction Webhook Service",
    description="API for processing payment transaction webhooks asynchronously",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Health"])
async def health_check():
    """Health check endpoint to verify service is running."""
    return {
        "status": "HEALTHY",
        "current_time": datetime.utcnow().isoformat() + "Z",
        "service": "walnut-transaction-service"
    }

@app.post(
    "/v1/webhooks/transactions",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=WebhookAck,
    tags=["Webhooks"]
)
async def webhook_handler(transaction: TransactionWebhook):
    """
    Handle incoming transaction webhooks.
    
    - **transaction_id**: Unique identifier for the transaction
    - **source_account**: Source account ID
    - **destination_account**: Destination account ID
    - **amount**: Transaction amount
    - **currency**: Currency code (e.g., INR, USD)
    """
    try:
        logger.info(f"Received webhook for transaction: {transaction.transaction_id}")
        # Process the transaction asynchronously
        transaction_id = await transaction_service.process_transaction(transaction)
        
        return WebhookAck(
            status="ACCEPTED",
            created_at=datetime.utcnow(),
            message=f"Webhook accepted for processing. Transaction ID: {transaction_id}",
            transaction_id=transaction_id
        )
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing webhook: {str(e)}"
        )

@app.get(
    "/v1/transactions/{transaction_id}",
    response_model=TransactionStatus,
    tags=["Transactions"]
)
async def get_transaction(transaction_id: str):
    """
    Retrieve the status of a transaction by its ID.
    
    - **transaction_id**: The ID of the transaction to retrieve
    """
    try:
        transaction = transaction_service.get_transaction(transaction_id)
        if not transaction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Transaction {transaction_id} not found"
            )
        return transaction
    except Exception as e:
        logger.error(f"Error retrieving transaction {transaction_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving transaction: {str(e)}"
        )

@app.get("/v1/tasks/{task_id}", tags=["Tasks"])
async def get_task_status(task_id: str):
    """
    Get the status of a background task.
    
    - **task_id**: The ID of the Celery task to check
    """
    try:
        return transaction_service.get_task_status(task_id)
    except Exception as e:
        logger.error(f"Error getting task status {task_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting task status: {str(e)}"
        )