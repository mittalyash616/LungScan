from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, EmailStr
from backend.utils.user_manager import get_user_by_email, create_user
from backend.utils.auth_utils import get_password_hash, verify_password, create_access_token

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

auth_router = APIRouter(tags=["Authentication"])

@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(profile: UserRegister):
    """Sign up a new user and hash their password."""
    hashed = get_password_hash(profile.password)
    success = create_user(profile.email, hashed, profile.full_name)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists."
        )
    
    return {"message": "Account created successfully. You can now login."}

@auth_router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """Authenticate and return a JWT access token."""
    user = get_user_by_email(credentials.email)
    
    if not user or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user["email"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "email": user["email"],
            "full_name": user["full_name"]
        }
    }
