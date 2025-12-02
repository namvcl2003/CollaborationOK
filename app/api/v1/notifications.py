from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.notification import (
    NotificationResponse, NotificationListResponse
)
from app.services.notification_service import NotificationService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter()

@router.get("/", response_model=NotificationListResponse)
def get_notifications(
    is_read: bool = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get user's notifications with pagination
    """
    notifications, total = NotificationService.get_user_notifications(
        db=db,
        user_id=current_user.UserId,
        is_read=is_read,
        page=page,
        page_size=page_size
    )

    total_pages = (total + page_size - 1) // page_size

    # Build notification items with TypeName and TypeCode populated
    items = []
    for notif in notifications:
        notif_dict = NotificationResponse.model_validate(notif).model_dump()
        if notif.notification_type:
            notif_dict["TypeName"] = notif.notification_type.TypeName
            notif_dict["TypeCode"] = notif.notification_type.TypeCode
        else:
            notif_dict["TypeName"] = None
            notif_dict["TypeCode"] = None
        items.append(notif_dict)

    return NotificationListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        unread_count=NotificationService.get_unread_count(db, current_user.UserId)
    )

@router.get("/unread-count")
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get count of unread notifications
    """
    count = NotificationService.get_unread_count(db, current_user.UserId)
    return {"unread_count": count}

@router.put("/{notification_id}/read")
def mark_notification_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Mark a notification as read
    """
    success = NotificationService.mark_as_read(
        db=db,
        notification_id=notification_id,
        user_id=current_user.UserId
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    return {"message": "Notification marked as read"}

@router.put("/mark-all-read")
def mark_all_as_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Mark all notifications as read for current user
    """
    NotificationService.mark_all_as_read(db, current_user.UserId)
    return {"message": "All notifications marked as read"}