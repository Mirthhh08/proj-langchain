from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base
import enum

class TransactionType(str, enum.Enum):
    EARNED = "earned"
    SPENT = "spent"
    AWARDED = "awarded"

class TransactionPurpose(str, enum.Enum):
    DAILY_LOGIN = "daily_login"
    PAPER_UPLOAD = "paper_upload"
    FEEDBACK = "feedback"
    DOWNLOAD = "download"
    ADMIN_AWARD = "admin_award"

class PointTransaction(Base):
    __tablename__ = "point_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_type = Column(SQLEnum(TransactionType), nullable=False)
    purpose = Column(SQLEnum(TransactionPurpose), nullable=False)
    points = Column(Integer, nullable=False)
    balance_after = Column(Integer, nullable=False)
    description = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="point_transactions")
