from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.points import PointTransaction, TransactionType, TransactionPurpose
from models.user import User

def get_user_points_balance(db: Session, user_id: int) -> int:
    """Get current points balance for user"""
    latest_transaction = db.query(PointTransaction)\
        .filter(PointTransaction.user_id == user_id)\
        .order_by(PointTransaction.id.desc())\
        .first()
    
    return latest_transaction.balance_after if latest_transaction else 0

def create_transaction(
    db: Session, 
    user_id: int, 
    transaction_type: TransactionType,
    purpose: TransactionPurpose,
    points: int,
    description: str = None
) -> PointTransaction:
    """Create a new point transaction"""
    current_balance = get_user_points_balance(db, user_id)
    
    if transaction_type == TransactionType.SPENT:
        new_balance = current_balance - points
        if new_balance < 0:
            raise ValueError("Insufficient points")
    else:
        new_balance = current_balance + points
    
    transaction = PointTransaction(
        user_id=user_id,
        transaction_type=transaction_type,
        purpose=purpose,
        points=points,
        balance_after=new_balance,
        description=description
    )
    
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    return transaction

def award_daily_login_points(db: Session, user_id: int) -> bool:
    """Award daily login points if eligible"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    
    now = datetime.utcnow()
    
    # Check if user already got points today
    if user.last_login:
        last_login_date = user.last_login.date()
        today = now.date()
        
        if last_login_date == today:
            return False  # Already awarded today
    
    # Award 10 points for daily login
    create_transaction(
        db, user_id, 
        TransactionType.EARNED, 
        TransactionPurpose.DAILY_LOGIN,
        10,
        "Daily login bonus"
    )
    
    # Update last login
    user.last_login = now
    db.commit()
    
    return True

def deduct_download_points(db: Session, user_id: int) -> bool:
    """Deduct 10 points for paper download"""
    current_balance = get_user_points_balance(db, user_id)
    
    if current_balance < 10:
        return False
    
    create_transaction(
        db, user_id,
        TransactionType.SPENT,
        TransactionPurpose.DOWNLOAD,
        10,
        "Paper download"
    )
    
    return True

def award_upload_points(db: Session, user_id: int):
    """Award 100 points for paper upload"""
    create_transaction(
        db, user_id,
        TransactionType.EARNED,
        TransactionPurpose.PAPER_UPLOAD,
        100,
        "Paper upload reward"
    )

def award_feedback_points(db: Session, user_id: int):
    """Award 5 points for providing feedback"""
    create_transaction(
        db, user_id,
        TransactionType.EARNED,
        TransactionPurpose.FEEDBACK,
        5,
        "Feedback submission reward"
    )
