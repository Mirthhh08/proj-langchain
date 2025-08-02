from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_active_user
from services.points_service import get_user_points_balance
from schemas.points import UserPointsBalance

router = APIRouter(prefix="/points", tags=["points"])

@router.get("/balance", response_model=UserPointsBalance)
def current_user_balance(db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    balance = get_user_points_balance(db, current_user.id)
    return UserPointsBalance(
        user_id=current_user.id,
        username=current_user.username,
        current_balance=balance,
        last_transaction_date=current_user.point_transactions[-1].created_at if current_user.point_transactions else None
    )
