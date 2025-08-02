from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator

class FeedbackBase(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional feedback comment")

class FeedbackCreate(FeedbackBase):
    paper_id: int = Field(..., description="ID of the paper being reviewed")
    
    @validator('comment')
    def validate_comment(cls, v):
        if v is not None and len(v.strip()) < 10:
            raise ValueError('Comment must be at least 10 characters long if provided')
        return v

class FeedbackUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)
    
    @validator('comment')
    def validate_comment(cls, v):
        if v is not None and len(v.strip()) < 10:
            raise ValueError('Comment must be at least 10 characters long if provided')
        return v

class FeedbackResponse(FeedbackBase):
    id: int
    paper_id: int
    user_id: int
    created_at: datetime
    user: Optional['UserResponse'] = None
    paper: Optional['PaperResponse'] = None
    
    class Config:
        from_attributes = True

class PaperFeedbackSummary(BaseModel):
    paper_id: int
    average_rating: float
    total_feedbacks: int
    rating_distribution: dict  # {1: count, 2: count, ...}
    recent_feedbacks: List[FeedbackResponse]

# Import to avoid circular imports
from schemas.user import UserResponse
from schemas.paper import PaperResponse
FeedbackResponse.model_rebuild()
