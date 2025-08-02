from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_active_user
from schemas.feedback import FeedbackCreate, FeedbackResponse
from models.paper import Feedback
from services.points_service import award_feedback_points

router = APIRouter(prefix="/feedback", tags=["feedback"])

@router.post("/", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def create_feedback(feedback_in: FeedbackCreate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    feedback = Feedback(
        **feedback_in.model_dump(),
        user_id=current_user.id
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    award_feedback_points(db, current_user.id)
    return feedback
