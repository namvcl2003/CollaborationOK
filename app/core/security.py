# # from datetime import datetime, timedelta
from app.utils.datetime_utils import vietnam_now
# # from typing import Optional
# # from jose import JWTError, jwt
# # from passlib.context import CryptContext
# # from app.config import settings

# # pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# # def verify_password(plain_password: str, hashed_password: str) -> bool:
# #     """Verify password against hash"""
# #     return pwd_context.verify(plain_password, hashed_password)

# # def get_password_hash(password: str) -> str:
# #     """Generate password hash"""
# #     return pwd_context.hash(password)

# # def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
# #     """Create JWT access token"""
# #     to_encode = data.copy()
# #     if expires_delta:
# #         expire = vietnam_now() + expires_delta
# #     else:
# #         expire = vietnam_now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
# #     to_encode.update({"exp": expire, "type": "access"})
# #     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
# #     return encoded_jwt

# # def create_refresh_token(data: dict) -> str:
# #     """Create JWT refresh token"""
# #     to_encode = data.copy()
# #     expire = vietnam_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
# #     to_encode.update({"exp": expire, "type": "refresh"})
# #     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
# #     return encoded_jwt

# # def decode_token(token: str) -> dict:
# #     """Decode and verify JWT token"""
# #     try:
# #         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
# #         return payload
# #     except JWTError:
# #         return None


# from datetime import datetime, timedelta
# from typing import Optional
# from jose import JWTError, jwt
# from passlib.context import CryptContext
# from app.config import settings

# # Cấu hình password context với bcrypt - fix lỗi password length
# pwd_context = CryptContext(
#     schemes=["bcrypt"],
#     deprecated="auto",
#     bcrypt__rounds=12,
#     bcrypt__ident="2b"  # Sử dụng 2b thay vì 2a
# )

# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     """Verify password against hash"""
#     try:
#         # Truncate password nếu quá dài (bcrypt limit 72 bytes)
#         if len(plain_password.encode('utf-8')) > 72:
#             plain_password = plain_password[:72]
#         return pwd_context.verify(plain_password, hashed_password)
#     except Exception as e:
#         print(f"Password verification error: {e}")
#         return False

# def get_password_hash(password: str) -> str:
#     """Generate password hash"""
#     try:
#         # Truncate password nếu quá dài
#         if len(password.encode('utf-8')) > 72:
#             password = password[:72]
#         return pwd_context.hash(password)
#     except Exception as e:
#         print(f"Password hashing error: {e}")
#         raise

# def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
#     """Create JWT access token"""
#     to_encode = data.copy()
#     if expires_delta:
#         expire = vietnam_now() + expires_delta
#     else:
#         expire = vietnam_now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
#     to_encode.update({"exp": expire, "type": "access"})
#     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
#     return encoded_jwt

# def create_refresh_token(data: dict) -> str:
#     """Create JWT refresh token"""
#     to_encode = data.copy()
#     expire = vietnam_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
#     to_encode.update({"exp": expire, "type": "refresh"})
#     encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
#     return encoded_jwt

# def decode_token(token: str) -> dict:
#     """Decode and verify JWT token"""
#     try:
#         payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
#         return payload
#     except JWTError as e:
#         print(f"Token decode error: {e}")
#         return None


from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import settings

# Cấu hình password context với bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12,
    bcrypt__ident="2b"
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    try:
        if len(plain_password.encode('utf-8')) > 72:
            plain_password = plain_password[:72]
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        print(f"Password verification error: {e}")
        return False

def get_password_hash(password: str) -> str:
    """Generate password hash"""
    try:
        if len(password.encode('utf-8')) > 72:
            password = password[:72]
        return pwd_context.hash(password)
    except Exception as e:
        print(f"Password hashing error: {e}")
        raise

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    # Convert UserId to string if it's an integer
    if "sub" in to_encode and isinstance(to_encode["sub"], int):
        to_encode["sub"] = str(to_encode["sub"])
    
    if expires_delta:
        expire = vietnam_now() + expires_delta
    else:
        expire = vietnam_now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    
    # Convert UserId to string if it's an integer
    if "sub" in to_encode and isinstance(to_encode["sub"], int):
        to_encode["sub"] = str(to_encode["sub"])
    
    expire = vietnam_now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Optional[dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError as e:
        print(f"Token decode error: {e}")
        return None