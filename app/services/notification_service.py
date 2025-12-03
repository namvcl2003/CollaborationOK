from typing import List
from datetime import datetime
from app.utils.datetime_utils import vietnam_now
from sqlalchemy.orm import Session, joinedload
from app.models.notification import Notification, NotificationType
from app.models.document import Document
from app.models.user import User
from app.services.email_service import EmailService
from app.config import settings
import asyncio
import threading
import logging

logger = logging.getLogger(__name__)

def send_email_in_background(coro):
    """Helper function to run async email function in background thread"""
    def run_async():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(coro)
            loop.close()
        except Exception as e:
            logger.error(f"Error sending email in background: {str(e)}")

    thread = threading.Thread(target=run_async, daemon=True)
    thread.start()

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
            CreatedAt=vietnam_now()
        )

        db.add(notification)
        db.commit()

        # Send email notification in background
        if assigned_to.Email:
            try:
                document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"
                send_email_in_background(
                    EmailService.send_document_assignment_email(
                        to_email=assigned_to.Email,
                        user_name=assigned_to.FullName,
                        document_title=document.Title,
                        document_number=document.DocumentNumber,
                        assigned_by=assigned_by.FullName,
                        document_link=document_link
                    )
                )
                logger.info(f"Email notification queued for {assigned_to.Email}")
            except Exception as e:
                logger.error(f"Failed to queue email notification: {str(e)}")
    
    @staticmethod
    def create_approval_notification(
        db: Session,
        document: Document,
        user: User,
        approved_by: User = None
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
            CreatedAt=vietnam_now()
        )

        db.add(notification)
        db.commit()

        # Send email notification in background
        if user.Email:
            try:
                document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"
                approved_by_name = approved_by.FullName if approved_by else "Quản lý"
                send_email_in_background(
                    EmailService.send_document_approved_email(
                        to_email=user.Email,
                        user_name=user.FullName,
                        document_title=document.Title,
                        document_number=document.DocumentNumber,
                        approved_by=approved_by_name,
                        document_link=document_link
                    )
                )
                logger.info(f"Approval email queued for {user.Email}")
            except Exception as e:
                logger.error(f"Failed to queue approval email: {str(e)}")
    
    @staticmethod
    def create_rejection_notification(
        db: Session,
        document: Document,
        user: User,
        reason: str,
        rejected_by: User = None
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
            CreatedAt=vietnam_now()
        )

        db.add(notification)
        db.commit()

        # Send email notification in background
        if user.Email:
            try:
                document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"
                rejected_by_name = rejected_by.FullName if rejected_by else "Quản lý"
                send_email_in_background(
                    EmailService.send_document_rejected_email(
                        to_email=user.Email,
                        user_name=user.FullName,
                        document_title=document.Title,
                        document_number=document.DocumentNumber,
                        rejected_by=rejected_by_name,
                        reason=reason,
                        document_link=document_link
                    )
                )
                logger.info(f"Rejection email queued for {user.Email}")
            except Exception as e:
                logger.error(f"Failed to queue rejection email: {str(e)}")
    
    @staticmethod
    def create_revision_notification(
        db: Session,
        document: Document,
        user: User,
        comments: str,
        requested_by: User = None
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
            CreatedAt=vietnam_now()
        )

        db.add(notification)
        db.commit()

        # Send email notification in background
        if user.Email:
            try:
                document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"
                requested_by_name = requested_by.FullName if requested_by else "Quản lý"
                send_email_in_background(
                    EmailService.send_document_revision_email(
                        to_email=user.Email,
                        user_name=user.FullName,
                        document_title=document.Title,
                        document_number=document.DocumentNumber,
                        requested_by=requested_by_name,
                        comments=comments,
                        document_link=document_link
                    )
                )
                logger.info(f"Revision email queued for {user.Email}")
            except Exception as e:
                logger.error(f"Failed to queue revision email: {str(e)}")
    
    @staticmethod
    def create_submission_notification(
        db: Session,
        document: Document,
        submitted_to: User,
        submitted_by: User
    ):
        """Create notification when subordinate submits document"""
        notification_type = db.query(NotificationType).filter(
            NotificationType.TypeCode == "DOC_ASSIGNED"
        ).first()

        notification = Notification(
            UserId=submitted_to.UserId,
            NotificationTypeId=notification_type.NotificationTypeId,
            DocumentId=document.DocumentId,
            Title="Văn bản mới được gửi đến",
            Message=f"Bạn có văn bản mới từ cấp dưới: {document.Title}",
            Link=f"/documents/{document.DocumentId}",
            IsRead=False,
            CreatedAt=vietnam_now()
        )

        db.add(notification)
        db.commit()

        # Send email notification in background
        if submitted_to.Email:
            try:
                document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"
                send_email_in_background(
                    EmailService.send_document_submitted_email(
                        to_email=submitted_to.Email,
                        user_name=submitted_to.FullName,
                        document_title=document.Title,
                        document_number=document.DocumentNumber,
                        submitted_by=submitted_by.FullName,
                        document_link=document_link
                    )
                )
                logger.info(f"Submission email queued for {submitted_to.Email}")
            except Exception as e:
                logger.error(f"Failed to queue submission email: {str(e)}")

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
            notification.ReadAt = vietnam_now()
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
            "ReadAt": vietnam_now()
        })
        db.commit()
    
    @staticmethod
    def get_unread_count(db: Session, user_id: int) -> int:
        """Get count of unread notifications"""
        return db.query(Notification).filter(
            Notification.UserId == user_id,
            Notification.IsRead == False
        ).count()