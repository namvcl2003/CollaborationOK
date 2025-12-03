# from datetime import datetime, timedelta
from app.utils.datetime_utils import vietnam_now
# from typing import Optional, Tuple
# from sqlalchemy.orm import Session
# from fastapi import HTTPException, status
# from app.models.user import User, RefreshToken
# from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
# from app.config import settings

# class AuthService:
#     @staticmethod
#     def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
#         """Authenticate user with username and password"""
#         user = db.query(User).filter(User.Username == username).first()
#         if not user:
#             return None
#         if not verify_password(password, user.PasswordHash):
#             return None
#         if not user.IsActive:
#             return None
#         return user
    
#     @staticmethod
#     def create_tokens(db: Session, user: User) -> Tuple[str, str]:
#         """Create access and refresh tokens for user"""
#         # Create access token
#         access_token = create_access_token(data={"sub": user.UserId})
        
#         # Create refresh token
#         refresh_token = create_refresh_token(data={"sub": user.UserId})
        
#         # Save refresh token to database
#         db_refresh_token = RefreshToken(
#             UserId=user.UserId,
#             Token=refresh_token,
#             ExpiresAt=vietnam_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
#             IsRevoked=False
#         )
#         db.add(db_refresh_token)
#         db.commit()
        
#         return access_token, refresh_token
    
#     @staticmethod
#     def refresh_access_token(db: Session, refresh_token: str) -> str:
#         """Refresh access token using refresh token"""
#         # Decode refresh token
#         payload = decode_token(refresh_token)
#         if not payload or payload.get("type") != "refresh":
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail="Invalid refresh token"
#             )
        
#         # Check if refresh token exists and is valid
#         db_token = db.query(RefreshToken).filter(
#             RefreshToken.Token == refresh_token,
#             RefreshToken.IsRevoked == False,
#             RefreshToken.ExpiresAt > vietnam_now()
#         ).first()
        
#         if not db_token:
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail="Refresh token expired or revoked"
#             )
        
#         # Get user
#         user = db.query(User).filter(User.UserId == db_token.UserId).first()
#         if not user or not user.IsActive:
#             raise HTTPException(
#                 status_code=status.HTTP_401_UNAUTHORIZED,
#                 detail="User not found or inactive"
#             )
        
#         # Create new access token
#         access_token = create_access_token(data={"sub": user.UserId})
        
#         return access_token
    
#     @staticmethod
#     def revoke_refresh_token(db: Session, refresh_token: str) -> bool:
#         """Revoke refresh token"""
#         db_token = db.query(RefreshToken).filter(RefreshToken.Token == refresh_token).first()
#         if db_token:
#             db_token.IsRevoked = True
#             db_token.RevokedAt = vietnam_now()
#             db.commit()
#             return True
#         return False
    
#     @staticmethod
#     def update_last_login(db: Session, user_id: int):
#         """Update user's last login timestamp"""
#         user = db.query(User).filter(User.UserId == user_id).first()
#         if user:
#             user.LastLoginAt = vietnam_now()
#             db.commit()



from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User, RefreshToken
from app.core.security import (
    verify_password, 
    get_password_hash, 
    create_access_token, 
    create_refresh_token, 
    decode_token
)
from app.config import settings

class AuthService:
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        """Authenticate user with username and password"""
        user = db.query(User).filter(User.Username == username).first()
        if not user:
            return None
        if not verify_password(password, user.PasswordHash):
            return None
        if not user.IsActive:
            return None
        return user
    
    @staticmethod
    def create_tokens(db: Session, user: User) -> Tuple[str, str]:
        """Create access and refresh tokens for user"""
        # CRITICAL: Pass user_id as string in sub claim
        access_token = create_access_token(data={"sub": str(user.UserId)})
        refresh_token = create_refresh_token(data={"sub": str(user.UserId)})
        
        # Save refresh token to database
        db_refresh_token = RefreshToken(
            UserId=user.UserId,
            Token=refresh_token,
            ExpiresAt=vietnam_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            IsRevoked=False
        )
        db.add(db_refresh_token)
        db.commit()
        
        return access_token, refresh_token
    
    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> str:
        """Refresh access token using refresh token"""
        # Decode refresh token
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Get user_id from token
        try:
            user_id = int(payload.get("sub"))
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token format"
            )
        
        # Check if refresh token exists and is valid
        db_token = db.query(RefreshToken).filter(
            RefreshToken.Token == refresh_token,
            RefreshToken.IsRevoked == False,
            RefreshToken.ExpiresAt > vietnam_now()
        ).first()
        
        if not db_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired or revoked"
            )
        
        # Get user
        user = db.query(User).filter(User.UserId == user_id).first()
        if not user or not user.IsActive:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new access token
        access_token = create_access_token(data={"sub": str(user.UserId)})
        
        return access_token
    
    @staticmethod
    def revoke_refresh_token(db: Session, refresh_token: str) -> bool:
        """Revoke refresh token"""
        db_token = db.query(RefreshToken).filter(RefreshToken.Token == refresh_token).first()
        if db_token:
            db_token.IsRevoked = True
            db_token.RevokedAt = vietnam_now()
            db.commit()
            return True
        return False
    
    @staticmethod
    def update_last_login(db: Session, user_id: int):
        """Update user's last login timestamp"""
        user = db.query(User).filter(User.UserId == user_id).first()
        if user:
            user.LastLoginAt = vietnam_now()
            db.commit()