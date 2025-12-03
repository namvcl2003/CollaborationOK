from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class SubmitDocumentRequest(BaseModel):
    ToUserId: int
    Comments: Optional[str] = None

class ApproveDocumentRequest(BaseModel):
    Comments: Optional[str] = None
    SendToNextLevel: bool = False
    NextLevelUserId: Optional[int] = None

class RejectDocumentRequest(BaseModel):
    Comments: str

class RequestRevisionRequest(BaseModel):
    SendBackToUserId: int
    Comments: str

# User info for workflow history
class WorkflowUserResponse(BaseModel):
    UserId: int
    Username: str
    FullName: str
    Email: str
    ProfilePicture: Optional[str] = None

    class Config:
        from_attributes = True

class WorkflowHistoryResponse(BaseModel):
    HistoryId: int
    DocumentId: int
    Action: str  # Action code (SUBMIT, APPROVE, etc)
    FromUserId: int
    from_user: Optional[WorkflowUserResponse] = None
    ToUserId: Optional[int] = None
    to_user: Optional[WorkflowUserResponse] = None
    FromWorkflowLevel: int
    ToWorkflowLevel: Optional[int] = None
    Comments: Optional[str] = None
    PreviousStatusName: Optional[str] = None
    NewStatusName: str
    CreatedAt: datetime  # Changed from ActionAt to match frontend

    class Config:
        from_attributes = True

class DocumentStatusResponse(BaseModel):
    StatusId: int
    StatusName: str
    StatusCode: str

    class Config:
        from_attributes = True

class DocumentForAssignmentResponse(BaseModel):
    DocumentId: int
    Title: str
    DocumentNumber: str
    Description: Optional[str] = None
    Priority: Optional[int] = None
    CurrentHandlerUserId: Optional[int] = None
    status: Optional[DocumentStatusResponse] = None

    class Config:
        from_attributes = True

class DocumentAssignmentResponse(BaseModel):
    AssignmentId: int
    DocumentId: int
    AssignedToUserId: int
    AssignedByUserId: int
    WorkflowLevel: int
    IsActive: bool
    DueDate: Optional[datetime] = None
    AssignedAt: datetime
    CompletedAt: Optional[datetime] = None
    document: Optional[DocumentForAssignmentResponse] = None
    assigned_by: Optional[WorkflowUserResponse] = None

    class Config:
        from_attributes = True