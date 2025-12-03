from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from app.utils.datetime_utils import vietnam_now
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.document import Document
from app.models.workflow import DocumentAssignment
from app.models.user import User
from app.services.email_service import EmailService
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class SchedulerService:
    """Service for scheduled tasks"""
    scheduler = None

    @staticmethod
    def start_scheduler():
        """Start the scheduler"""
        if SchedulerService.scheduler is None:
            SchedulerService.scheduler = AsyncIOScheduler()

            # Kiểm tra văn bản quá hạn mỗi ngày lúc 9:00 AM
            SchedulerService.scheduler.add_job(
                SchedulerService.check_overdue_documents,
                trigger=CronTrigger(hour=9, minute=0),
                id='check_overdue_documents',
                name='Check overdue documents daily',
                replace_existing=True
            )

            # Có thể kiểm tra ngay khi start (for testing)
            # SchedulerService.scheduler.add_job(
            #     SchedulerService.check_overdue_documents,
            #     'interval',
            #     minutes=5,
            #     id='check_overdue_documents_test'
            # )

            SchedulerService.scheduler.start()
            logger.info("Scheduler started successfully")

    @staticmethod
    def shutdown_scheduler():
        """Shutdown the scheduler"""
        if SchedulerService.scheduler:
            SchedulerService.scheduler.shutdown()
            logger.info("Scheduler shutdown")

    @staticmethod
    async def check_overdue_documents():
        """Check for overdue documents and send email notifications"""
        logger.info("Starting overdue documents check...")

        db: Session = SessionLocal()
        try:
            # Lấy tất cả các assignment đang pending và chưa hoàn thành
            current_time = vietnam_now()

            # Tìm các assignment quá hạn
            overdue_assignments = db.query(DocumentAssignment).join(
                Document, DocumentAssignment.DocumentId == Document.DocumentId
            ).filter(
                DocumentAssignment.CompletedAt == None,  # Chưa hoàn thành
                DocumentAssignment.DueDate < current_time,  # Quá hạn
                DocumentAssignment.IsActive == True  # Assignment còn active
            ).all()

            logger.info(f"Found {len(overdue_assignments)} overdue documents")

            for assignment in overdue_assignments:
                try:
                    # Lấy thông tin user và document
                    user = db.query(User).filter(
                        User.UserId == assignment.AssignedToUserId
                    ).first()

                    document = db.query(Document).filter(
                        Document.DocumentId == assignment.DocumentId
                    ).first()

                    if user and user.Email and document:
                        # Format due date
                        due_date_str = assignment.DueDate.strftime("%d/%m/%Y %H:%M")
                        document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"

                        # Gửi email thông báo quá hạn
                        await EmailService.send_document_overdue_email(
                            to_email=user.Email,
                            user_name=user.FullName,
                            document_title=document.Title,
                            document_number=document.DocumentNumber,
                            due_date=due_date_str,
                            document_link=document_link
                        )

                        logger.info(f"Sent overdue email to {user.Email} for document {document.DocumentId}")

                except Exception as e:
                    logger.error(f"Error sending overdue email for assignment {assignment.AssignmentId}: {str(e)}")
                    continue

            logger.info("Overdue documents check completed")

        except Exception as e:
            logger.error(f"Error checking overdue documents: {str(e)}")
        finally:
            db.close()

    @staticmethod
    async def check_upcoming_due_documents():
        """Check for documents due soon (within 24 hours) and send reminder emails"""
        logger.info("Starting upcoming due documents check...")

        db: Session = SessionLocal()
        try:
            from datetime import timedelta

            current_time = vietnam_now()
            tomorrow = current_time + timedelta(hours=24)

            # Tìm các assignment sắp đến hạn trong 24h tới
            upcoming_assignments = db.query(DocumentAssignment).join(
                Document, DocumentAssignment.DocumentId == Document.DocumentId
            ).filter(
                DocumentAssignment.CompletedAt == None,  # Chưa hoàn thành
                DocumentAssignment.DueDate > current_time,  # Chưa quá hạn
                DocumentAssignment.DueDate <= tomorrow,  # Sắp đến hạn trong 24h
                DocumentAssignment.IsActive == True  # Assignment còn active
            ).all()

            logger.info(f"Found {len(upcoming_assignments)} documents due soon")

            for assignment in upcoming_assignments:
                try:
                    user = db.query(User).filter(
                        User.UserId == assignment.AssignedToUserId
                    ).first()

                    document = db.query(Document).filter(
                        Document.DocumentId == assignment.DocumentId
                    ).first()

                    if user and user.Email and document:
                        due_date_str = assignment.DueDate.strftime("%d/%m/%Y %H:%M")
                        document_link = f"{settings.CORS_ORIGINS[0]}/documents/{document.DocumentId}"

                        # Có thể tạo template email riêng cho reminder
                        # Hoặc dùng lại template overdue với message khác
                        await EmailService.send_document_overdue_email(
                            to_email=user.Email,
                            user_name=user.FullName,
                            document_title=document.Title,
                            document_number=document.DocumentNumber,
                            due_date=due_date_str,
                            document_link=document_link
                        )

                        logger.info(f"Sent reminder email to {user.Email} for document {document.DocumentId}")

                except Exception as e:
                    logger.error(f"Error sending reminder email for assignment {assignment.AssignmentId}: {str(e)}")
                    continue

            logger.info("Upcoming due documents check completed")

        except Exception as e:
            logger.error(f"Error checking upcoming due documents: {str(e)}")
        finally:
            db.close()
