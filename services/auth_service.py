from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from jose import jwt
from core.security import pwd_context, create_access_token
from models.user import User, UserRole
from schemas.user import UserCreate
from core.exceptions import ConflictException, UnauthorizedException
from config import settings

# Helper

def get_user_by_username_or_email(db: Session, identifier: str):
    return db.query(User).filter(
        (User.username == identifier) | (User.email == identifier)
    ).first()

def create_user(db: Session, user_in: UserCreate) -> User:
    # Check duplicates
    if db.query(User).filter((User.username == user_in.username) | (User.email == user_in.email)).first():
        raise ConflictException("Username or email already exists")

    hashed_pw = pwd_context.hash(user_in.password)
    db_user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_pw,
        full_name=user_in.full_name,
        institution=user_in.institution,
        interests=user_in.interests,
        role=UserRole.MEMBER,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username_or_email(db, username)
    if not user:
        return None
    if not pwd_context.verify(password, user.hashed_password):
        return None
    return user
