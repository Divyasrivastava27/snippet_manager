import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, Token, UserLogin
from app.core.security import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from app.api.deps import get_current_active_user

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""

    print("🔹 Received registration request:", user_data.dict())

    # Check if email exists
    existing_email = db.query(User).filter(User.email == user_data.email).first()
    print("🔍 Checking if email exists:", existing_email)
    if existing_email:
        print("❌ Email already registered:", user_data.email)
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Check if username exists
    existing_username = db.query(User).filter(User.username == user_data.username).first()
    print("🔍 Checking if username exists:", existing_username)
    if existing_username:
        print("❌ Username already taken:", user_data.username)
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )

    # Create user object
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password)
    )
    print("🧩 Creating new user object:", user)

    # Save to database
    try:
        db.add(user)
        print("💾 Added user to session.")
        db.commit()
        print("✅ Database commit successful.")
        db.refresh(user)
        print("🔄 Refreshed user object:", user)
    except Exception as e:
        db.rollback()
        print("🚨 Error during user creation:", e)
        raise HTTPException(status_code=500, detail="Internal Server Error")

    logging.info(f"New user registered: {user.email}")
    print("🎉 New user registered successfully:", user.email)

    return user



@router.post("/login", response_model=Token)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login and get access token"""
    
    # Find user
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_active_user)):
    """Get current user info"""
    return current_user