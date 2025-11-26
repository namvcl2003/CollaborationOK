# from typing import Generator, Optional
# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from jose import jwt, JWTError
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.models.user import User
# from app.core.security import decode_token
# from app.config import settings

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

# def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     db: Session = Depends(get_db)
# ) -> User:
#     """Get current authenticated user"""
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#         headers={"WWW-Authenticate": "Bearer"},
#     )
    
#     payload = decode_token(token)
#     if payload is None:
#         raise credentials_exception
    
#     user_id: int = payload.get("sub")
#     token_type: str = payload.get("type")
    
#     if user_id is None or token_type != "access":
#         raise credentials_exception
    
#     user = db.query(User).filter(User.UserId == user_id).first()
#     if user is None:
#         raise credentials_exception
    
#     if not user.IsActive:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Inactive user"
#         )
    
#     return user

# def get_current_active_user(
#     current_user: User = Depends(get_current_user)
# ) -> User:
#     """Get current active user"""
#     if not current_user.IsActive:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Inactive user"
#         )
#     return current_user

# def require_role(required_level: int):
#     """Dependency to check if user has required role level"""
#     def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
#         if current_user.role.RoleLevel < required_level:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail=f"Requires role level {required_level} or higher"
#             )
#         return current_user
#     return role_checker


from typing import Generator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.core.security import decode_token
from app.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = decode_token(token)
        if payload is None:
            raise credentials_exception
        
        # Get user_id from sub claim and convert to int
        user_id_str: str = payload.get("sub")
        token_type: str = payload.get("type")
        
        if user_id_str is None or token_type != "access":
            raise credentials_exception
        
        try:
            user_id = int(user_id_str)
        except ValueError:
            raise credentials_exception
        
    except (JWTError, ValueError, AttributeError) as e:
        print(f"Token validation error: {e}")
        raise credentials_exception
    
    user = db.query(User).filter(User.UserId == user_id).first()
    if user is None:
        raise credentials_exception
    
    if not user.IsActive:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    return user

def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user"""
    if not current_user.IsActive:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    return current_user

def require_role(required_level: int):
    """Dependency to check if user has required role level"""
    def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role.RoleLevel < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires role level {required_level} or higher"
            )
        return current_user
    return role_checker