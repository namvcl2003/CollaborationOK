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

class WorkflowHistoryResponse(BaseModel):
    HistoryId: int
    DocumentId: int
    ActionName: str
    ActionCode: str
    FromUserId: int
    FromUserName: Optional[str] = None
    ToUserId: Optional[int] = None
    ToUserName: Optional[str] = None
    FromWorkflowLevel: int
    ToWorkflowLevel: Optional[int] = None
    Comments: Optional[str] = None
    PreviousStatusName: Optional[str] = None
    NewStatusName: str
    ActionAt: datetime
    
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
    
    class Config:
        from_attributes = True