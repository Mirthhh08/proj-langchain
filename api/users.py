from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_active_user, require_admin
from services.user_service import get_user_by_id, update_user
from services.points_service import get_user_points_balance
from schemas.user import UserResponse, UserUpdate
from schemas.points import PointsHistoryResponse

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/{user_id}", response_model=UserResponse)
def read_user(user_id: int, db: Session = Depends(get_db)):
    return get_user_by_id(db, user_id)

@router.put("/{user_id}", response_model=UserResponse)
def update_user_profile(user_id: int, user_in: UserUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    if current_user.id != user_id and current_user.role.name != "admin":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return update_user(db, user_id, user_in)

@router.get("/{user_id}/points", response_model=dict)
def get_points_balance(user_id: int, db: Session = Depends(get_db)):
    balance = get_user_points_balance(db, user_id)
    return {"user_id": user_id, "balance": balance}
