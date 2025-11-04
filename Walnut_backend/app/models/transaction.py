from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from uuid import UUID


class TransactionWebhook(BaseModel):
    transaction_id: UUID
    source_account: str
    destination_account: str
    amount: float
    currency: str


class TransactionStatus(BaseModel):
    transaction_id: UUID
    source_account: str
    destination_account: str
    amount: float
    currency: str
    status: str
    created_at: datetime
    processed_at: Optional[datetime] = None