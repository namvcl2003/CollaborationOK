from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime

# Simple role and department schemas
class SimpleRoleResponse(BaseModel):
    RoleName: str

    class Config:
        from_attributes = True

class SimpleDepartmentResponse(BaseModel):
    DepartmentName: str

    class Config:
        from_attributes = True

# User response schema for document details
class UserBasicResponse(BaseModel):
    UserId: int
    Username: str
    FullName: str
    Email: str
    ProfilePicture: Optional[str] = None
    RoleId: int
    role: Optional[SimpleRoleResponse] = None
    DepartmentId: Optional[int] = None
    department: Optional[SimpleDepartmentResponse] = None

    class Config:
        from_attributes = True

class DocumentCategoryResponse(BaseModel):
    CategoryId: int
    CategoryName: str
    CategoryCode: str
    Description: Optional[str] = None

    class Config:
        from_attributes = True

class DocumentStatusResponse(BaseModel):
    StatusId: int
    StatusName: str
    StatusCode: str
    Description: Optional[str] = None

    class Config:
        from_attributes = True

class DocumentCreate(BaseModel):
    Title: str = Field(..., max_length=500)
    Description: Optional[str] = None
    CategoryId: int
    Priority: int = Field(default=2, ge=1, le=3)
    DueDate: Optional[datetime] = None

class DocumentUpdate(BaseModel):
    Title: Optional[str] = Field(None, max_length=500)
    Description: Optional[str] = None
    CategoryId: Optional[int] = None
    Priority: Optional[int] = Field(None, ge=1, le=3)
    DueDate: Optional[datetime] = None

class DocumentVersionResponse(BaseModel):
    VersionId: int
    DocumentId: int
    VersionNumber: int
    FileName: str
    FilePath: str
    FileSize: Optional[int] = None
    CreatedByUserId: int
    created_by: Optional[UserBasicResponse] = None  # Thông tin người tạo version
    ChangeDescription: Optional[str] = None
    IsCurrentVersion: bool
    CreatedAt: datetime

    class Config:
        from_attributes = True

class DocumentResponse(BaseModel):
    DocumentId: int
    DocumentNumber: str
    Title: str
    Description: Optional[str] = None
    CategoryId: int
    StatusId: int
    CreatedByUserId: int
    CurrentHandlerUserId: Optional[int] = None
    CurrentWorkflowLevel: int
    FileName: str
    FileExtension: str
    FileSize: Optional[int] = None
    DepartmentId: int
    Priority: int
    DueDate: Optional[datetime] = None
    SubmittedAt: Optional[datetime] = None
    ApprovedAt: Optional[datetime] = None
    RejectedAt: Optional[datetime] = None
    CompletedAt: Optional[datetime] = None
    CreatedAt: datetime
    UpdatedAt: datetime
    
    class Config:
        from_attributes = True

class DocumentWithDetails(DocumentResponse):
    category: Optional[DocumentCategoryResponse] = None
    status: Optional[DocumentStatusResponse] = None
    current_version: Optional[DocumentVersionResponse] = None
    created_by: Optional[UserBasicResponse] = None
    current_handler: Optional[UserBasicResponse] = None

class DocumentListResponse(BaseModel):
    items: List[DocumentWithDetails]
    total: int
    page: int
    page_size: int
    total_pages: int

class CommentCreate(BaseModel):
    CommentText: str
    ParentCommentId: Optional[int] = None

class CommentResponse(BaseModel):
    CommentId: int
    DocumentId: int
    VersionId: Optional[int] = None
    UserId: int
    CommentText: str
    ParentCommentId: Optional[int] = None
    IsResolved: bool
    ResolvedByUserId: Optional[int] = None
    ResolvedAt: Optional[datetime] = None
    CreatedAt: datetime
    UpdatedAt: datetime
    
    class Config:
        from_attributes = True