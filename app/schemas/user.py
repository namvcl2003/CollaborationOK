from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class RoleBase(BaseModel):
    RoleName: str
    RoleLevel: int
    Description: Optional[str] = None

class RoleResponse(RoleBase):
    RoleId: int

    class Config:
        from_attributes = True

class DepartmentBase(BaseModel):
    DepartmentName: str
    DepartmentCode: str
    Description: Optional[str] = None

class DepartmentResponse(DepartmentBase):
    DepartmentId: int
    ManagerUserId: Optional[int] = None
    ViceManagerUserId: Optional[int] = None
    IsActive: bool

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    Username: str
    Email: EmailStr
    FullName: str
    ProfilePicture: Optional[str] = None
    RoleId: int
    DepartmentId: Optional[int] = None

class UserCreate(UserBase):
    Password: str = Field(..., min_length=8)

class UserUpdate(BaseModel):
    Email: Optional[EmailStr] = None
    FullName: Optional[str] = None
    RoleId: Optional[int] = None
    DepartmentId: Optional[int] = None
    IsActive: Optional[bool] = None

class UserResponse(UserBase):
    UserId: int
    IsActive: bool
    LastLoginAt: Optional[datetime] = None
    CreatedAt: datetime
    UpdatedAt: datetime

    class Config:
        from_attributes = True

class UserWithDetails(UserResponse):
    role: Optional[RoleResponse] = None
    department: Optional[DepartmentResponse] = None

    class Config:
        from_attributes = True

# ============================================================================
# SCHEMAS MỚI CHO USER MANAGEMENT - Nhận từ frontend (snake_case)
# ============================================================================

class UserCreateRequest(BaseModel):
    """Schema nhận từ frontend khi tạo user mới"""
    username: str
    password: str = Field(..., min_length=6)
    email: str
    full_name: str
    role_id: int
    department_id: Optional[int] = None

class UserUpdateRequest(BaseModel):
    """Schema nhận từ frontend khi update user"""
    email: Optional[str] = None
    full_name: Optional[str] = None
    profile_picture: Optional[str] = None
    role_id: Optional[int] = None
    department_id: Optional[int] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None

class UserProfileUpdateRequest(BaseModel):
    """Schema cho user tự cập nhật profile của mình"""
    full_name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None  # Mật khẩu mới (optional)