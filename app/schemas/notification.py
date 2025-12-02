from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class NotificationResponse(BaseModel):
    NotificationId: int
    UserId: int
    NotificationTypeId: int
    DocumentId: Optional[int] = None
    CommentId: Optional[int] = None
    Title: str
    Message: str
    Link: Optional[str] = None
    IsRead: bool
    ReadAt: Optional[datetime] = None
    CreatedAt: datetime

    # These will be populated manually from notification_type relationship
    TypeName: Optional[str] = None
    TypeCode: Optional[str] = None

    class Config:
        from_attributes = True

class NotificationListResponse(BaseModel):
    items: List[NotificationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    unread_count: int