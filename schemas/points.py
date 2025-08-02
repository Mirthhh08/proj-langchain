from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field
from models.points import TransactionType, TransactionPurpose

class PointTransactionBase(BaseModel):
    points: int = Field(..., description="Number of points in transaction")
    description: Optional[str] = Field(None, max_length=500)

class PointTransactionCreate(PointTransactionBase):
    user_id: int
    transaction_type: TransactionType
    purpose: TransactionPurpose

class PointTransactionResponse(PointTransactionBase):
    id: int
    user_id: int
    transaction_type: TransactionType
    purpose: TransactionPurpose
    balance_after: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserPointsBalance(BaseModel):
    user_id: int
    username: str
    current_balance: int
    last_transaction_date: Optional[datetime]

class PointsHistoryResponse(BaseModel):
    transactions: List[PointTransactionResponse]
    total_earned: int
    total_spent: int
    current_balance: int

class AdminPointsAward(BaseModel):
    user_id: int
    points: int = Field(..., ge=1, le=10000, description="Points to award (1-10000)")
    reason: Optional[str] = Field(None, max_length=200, description="Reason for awarding points")
