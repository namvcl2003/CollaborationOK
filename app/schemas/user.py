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