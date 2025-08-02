from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import require_admin
from services.user_service import get_user_by_id
from services.points_service import create_transaction
from schemas.user import UserResponse, UserRoleUpdate
from schemas.points import AdminPointsAward
from models.points import TransactionType, TransactionPurpose

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])

@router.get("/users", response_model=list[UserResponse])
def list_users(skip: int = Query(0, ge=0), limit: int = Query(50, le=100), db: Session = Depends(get_db)):
    return db.query(UserResponse.model_config['from_attributes']).offset(skip).limit(limit).all()

@router.get("/users/{user_id}", response_model=UserResponse)
def admin_get_user(user_id: int, db: Session = Depends(get_db)):
    return get_user_by_id(db, user_id)

@router.put("/users/{user_id}", response_model=UserResponse)
def admin_update_role(user_id: int, role_update: UserRoleUpdate, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    user.role = role_update.role
    db.commit()
    db.refresh(user)
    return user

@router.put("/add-points-to-user/{user_id}")
def admin_award_points(user_id: int, award: AdminPointsAward, db: Session = Depends(get_db)):
    create_transaction(
        db, user_id,
        TransactionType.AWARDED,
        TransactionPurpose.ADMIN_AWARD,
        award.points,
        award.reason or "Admin awarded points"
    )
    return {"message": f"{award.points} points awarded to user {user_id}"}
