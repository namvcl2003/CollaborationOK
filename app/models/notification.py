from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class NotificationType(Base):
    __tablename__ = "NotificationTypes"
    
    NotificationTypeId = Column(Integer, primary_key=True, index=True)
    TypeName = Column(String(100), unique=True, nullable=False)
    TypeCode = Column(String(50), unique=True, nullable=False)
    Description = Column(String(255))
    
    notifications = relationship("Notification", back_populates="notification_type")

class Notification(Base):
    __tablename__ = "Notifications"
    
    NotificationId = Column(Integer, primary_key=True, index=True)
    UserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False, index=True)
    NotificationTypeId = Column(Integer, ForeignKey("NotificationTypes.NotificationTypeId"), nullable=False)
    
    DocumentId = Column(Integer, ForeignKey("Documents.DocumentId"))
    CommentId = Column(Integer, ForeignKey("DocumentComments.CommentId"))
    
    Title = Column(String(255), nullable=False)
    Message = Column(Text, nullable=False)
    Link = Column(String(500))
    
    IsRead = Column(Boolean, default=False, index=True)
    ReadAt = Column(DateTime(timezone=True))
    
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), index=True)
    
    notification_type = relationship("NotificationType", back_populates="notifications")