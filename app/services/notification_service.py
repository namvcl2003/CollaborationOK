from typing import List
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from app.models.notification import Notification, NotificationType
from app.models.document import Document
from app.models.user import User

class NotificationService:
    @staticmethod
    def create_assignment_notification(
        db: Session,
        document: Document,
        assigned_to: User,
        assigned_by: User
    ):
        """Create notification for document assignment"""
        notification_type = db.query(NotificationType).filter(
            NotificationType.TypeCode == "DOC_ASSIGNED"
        ).first()
        
        notification = Notification(
            UserId=assigned_to.UserId,
            NotificationTypeId=notification_type.NotificationTypeId,
            DocumentId=document.DocumentId,
            Title="Văn bản mới được giao",
            Message=f"Bạn có văn bản mới cần xem xét: {document.Title}",
            Link=f"/documents/{document.DocumentId}",
            IsRead=False,
            CreatedAt=datetime.utcnow()
        )
        
        db.add(notification)
        db.commit()
    
    @staticmethod
    def create_approval_notification(
        db: Session,
        document: Document,
        user: User
    ):
        """Create notification for document approval"""
        notification_type = db.query(NotificationType).filter(
            NotificationType.TypeCode == "DOC_APPROVED"
        ).first()
        
        notification = Notification(
            UserId=user.UserId,
            NotificationTypeId=notification_type.NotificationTypeId,
            DocumentId=document.DocumentId,
            Title="Văn bản đã được phê duyệt",
            Message=f"Văn bản của bạn đã được phê duyệt: {document.Title}",
            Link=f"/documents/{document.DocumentId}",
            IsRead=False,
            CreatedAt=datetime.utcnow()
        )
        
        db.add(notification)
        db.commit()
    
    @staticmethod
    def create_rejection_notification(
        db: Session,
        document: Document,
        user: User,
        reason: str
    ):
        """Create notification for document rejection"""
        notification_type = db.query(NotificationType).filter(
            NotificationType.TypeCode == "DOC_REJECTED"
        ).first()
        
        notification = Notification(
            UserId=user.UserId,
            NotificationTypeId=notification_type.NotificationTypeId,
            DocumentId=document.DocumentId,
            Title="Văn bản bị từ chối",
            Message=f"Văn bản của bạn bị từ chối: {document.Title}. Lý do: {reason}",
            Link=f"/documents/{document.DocumentId}",
            IsRead=False,
            CreatedAt=datetime.utcnow()
        )
        
        db.add(notification)
        db.commit()
    
    @staticmethod
    def create_revision_notification(
        db: Session,
        document: Document,
        user: User,
        comments: str
    ):
        """Create notification for revision request"""
        notification_type = db.query(NotificationType).filter(
            NotificationType.TypeCode == "DOC_REVISION_REQUESTED"
        ).first()
        
        notification = Notification(
            UserId=user.UserId,
            NotificationTypeId=notification_type.NotificationTypeId,
            DocumentId=document.DocumentId,
            Title="Yêu cầu chỉnh sửa văn bản",
            Message=f"Văn bản cần chỉnh sửa: {document.Title}. Ghi chú: {comments}",
            Link=f"/documents/{document.DocumentId}",
            IsRead=False,
            CreatedAt=datetime.utcnow()
        )
        
        db.add(notification)
        db.commit()
    
    @staticmethod
    def get_user_notifications(
        db: Session,
        user_id: int,
        is_read: bool = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Notification], int]:
        """Get user notifications with pagination"""
        query = db.query(Notification).options(
            joinedload(Notification.notification_type)
        ).filter(Notification.UserId == user_id)

        if is_read is not None:
            query = query.filter(Notification.IsRead == is_read)

        total = query.count()

        notifications = query.order_by(
            Notification.CreatedAt.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()

        return notifications, total
    
    @staticmethod
    def mark_as_read(db: Session, notification_id: int, user_id: int) -> bool:
        """Mark notification as read"""
        notification = db.query(Notification).filter(
            Notification.NotificationId == notification_id,
            Notification.UserId == user_id
        ).first()
        
        if notification:
            notification.IsRead = True
            notification.ReadAt = datetime.utcnow()
            db.commit()
            return True
        
        return False
    
    @staticmethod
    def mark_all_as_read(db: Session, user_id: int):
        """Mark all notifications as read for user"""
        db.query(Notification).filter(
            Notification.UserId == user_id,
            Notification.IsRead == False
        ).update({
            "IsRead": True,
            "ReadAt": datetime.utcnow()
        })
        db.commit()
    
    @staticmethod
    def get_unread_count(db: Session, user_id: int) -> int:
        """Get count of unread notifications"""
        return db.query(Notification).filter(
            Notification.UserId == user_id,
            Notification.IsRead == False
        ).count()