from typing import Optional
from pydantic import BaseModel, Field
from models.user import UserRole
from schemas.user import UserCreate, UserResponse

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Token expiration time in seconds")

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[UserRole] = None

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=1)

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: 'UserResponse'
    message: Optional[str] = None

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# Import here to avoid circular imports
from schemas.user import UserResponse
LoginResponse.model_rebuild()
