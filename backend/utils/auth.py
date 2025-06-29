from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from database.database import get_db
from database.models import Driver, Staff
import os
from dotenv import load_dotenv

load_dotenv()

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token security
security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    """Verify and decode a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        phone: str = payload.get("sub")
        user_type: str = payload.get("user_type", "driver")
        if phone is None:
            return None
        return {"phone": phone, "user_type": user_type}
    except JWTError:
        return None

def get_current_driver(token: str = Depends(security), db: Session = Depends(get_db)) -> Driver:
    """Get the current authenticated driver"""
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token_data = verify_token(token.credentials)
    if token_data is None or token_data.get("user_type") != "driver":
        raise credentials_exception
    
    phone = token_data.get("phone")
    driver = db.query(Driver).filter(Driver.phone == phone).first()
    if driver is None:
        raise credentials_exception
    
    return driver

def get_current_staff(token: str = Depends(security), db: Session = Depends(get_db)) -> Staff:
    """Get the current authenticated staff member"""
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token_data = verify_token(token.credentials)
    if token_data is None or token_data.get("user_type") != "staff":
        raise credentials_exception
    
    phone = token_data.get("phone")
    staff = db.query(Staff).filter(Staff.phone == phone).first()
    if staff is None:
        raise credentials_exception
    
    return staff 