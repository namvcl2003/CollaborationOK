from typing import Optional
from datetime import datetime
from app.utils.datetime_utils import vietnam_now
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.document import Document, DocumentStatus
from app.models.workflow import DocumentWorkflowHistory, DocumentAssignment, WorkflowAction
from app.models.user import User
from app.services.notification_service import NotificationService

class WorkflowService:
    @staticmethod
    def submit_document(
        db: Session,
        document_id: int,
        to_user_id: int,
        comments: Optional[str],
        from_user: User
    ) -> Document:
        """Submit document to next level"""
        document = db.query(Document).filter(Document.DocumentId == document_id).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Verify user is current handler
        if document.CurrentHandlerUserId != from_user.UserId:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not the current handler of this document"
            )
        
        # Get target user
        to_user = db.query(User).filter(User.UserId == to_user_id).first()
        if not to_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target user not found"
            )
        
        # Verify target user is in same department
        if to_user.DepartmentId != from_user.DepartmentId:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot submit to user in different department"
            )
        
        # Verify target user has higher level
        if to_user.role.RoleLevel <= from_user.role.RoleLevel:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Can only submit to higher level user"
            )
        
        # Get appropriate status
        if from_user.role.RoleLevel == 1:  # Assistant
            new_status = db.query(DocumentStatus).filter(
                DocumentStatus.StatusCode == "PENDING"
            ).first()
        else:  # Vice Manager
            new_status = db.query(DocumentStatus).filter(
                DocumentStatus.StatusCode == "IN_REVIEW"
            ).first()
        
        # Get submit action
        submit_action = db.query(WorkflowAction).filter(
            WorkflowAction.ActionCode == "SUBMIT"
        ).first()
        
        # Update document
        old_status_id = document.StatusId
        document.StatusId = new_status.StatusId
        document.CurrentHandlerUserId = to_user_id
        document.CurrentWorkflowLevel = to_user.role.RoleLevel
        document.SubmittedAt = vietnam_now()
        document.UpdatedAt = vietnam_now()
        
        # Create workflow history
        history = DocumentWorkflowHistory(
            DocumentId=document_id,
            ActionId=submit_action.ActionId,
            FromUserId=from_user.UserId,
            ToUserId=to_user_id,
            FromWorkflowLevel=from_user.role.RoleLevel,
            ToWorkflowLevel=to_user.role.RoleLevel,
            Comments=comments,
            PreviousStatusId=old_status_id,
            NewStatusId=new_status.StatusId,
            ActionAt=vietnam_now()
        )
        db.add(history)
        
        # Deactivate old assignment
        db.query(DocumentAssignment).filter(
            DocumentAssignment.DocumentId == document_id,
            DocumentAssignment.IsActive == True
        ).update({"IsActive": False, "CompletedAt": vietnam_now()})
        
        # Create new assignment
        assignment = DocumentAssignment(
            DocumentId=document_id,
            AssignedToUserId=to_user_id,
            AssignedByUserId=from_user.UserId,
            WorkflowLevel=to_user.role.RoleLevel,
            IsActive=True,
            DueDate=document.DueDate,
            AssignedAt=vietnam_now()
        )
        db.add(assignment)
        
        db.commit()
        db.refresh(document)

        # Send notification when document is submitted
        NotificationService.create_submission_notification(
            db, document, submitted_to=to_user, submitted_by=from_user
        )

        return document
    
    @staticmethod
    def approve_document(
        db: Session,
        document_id: int,
        comments: Optional[str],
        send_to_next_level: bool,
        next_level_user_id: Optional[int],
        approver: User
    ) -> Document:
        """Approve document"""
        document = db.query(Document).filter(Document.DocumentId == document_id).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        if document.CurrentHandlerUserId != approver.UserId:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not the current handler of this document"
            )
        
        approve_action = db.query(WorkflowAction).filter(
            WorkflowAction.ActionCode == "APPROVE"
        ).first()
        
        old_status_id = document.StatusId
        
        if send_to_next_level and next_level_user_id:
            # Send to next level (Vice Manager -> Manager)
            next_user = db.query(User).filter(User.UserId == next_level_user_id).first()
            if not next_user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Next level user not found"
                )
            
            in_review_status = db.query(DocumentStatus).filter(
                DocumentStatus.StatusCode == "IN_REVIEW"
            ).first()
            
            document.StatusId = in_review_status.StatusId
            document.CurrentHandlerUserId = next_level_user_id
            document.CurrentWorkflowLevel = next_user.role.RoleLevel
            document.UpdatedAt = vietnam_now()
            
            # Create assignment
            assignment = DocumentAssignment(
                DocumentId=document_id,
                AssignedToUserId=next_level_user_id,
                AssignedByUserId=approver.UserId,
                WorkflowLevel=next_user.role.RoleLevel,
                IsActive=True,
                DueDate=document.DueDate,
                AssignedAt=vietnam_now()
            )
            db.add(assignment)
            
            # Notification
            NotificationService.create_assignment_notification(
                db, document, next_user, approver
            )
        else:
            # Final approval
            approved_status = db.query(DocumentStatus).filter(
                DocumentStatus.StatusCode == "APPROVED"
            ).first()
            
            document.StatusId = approved_status.StatusId
            document.ApprovedAt = vietnam_now()
            document.CompletedAt = vietnam_now()
            document.UpdatedAt = vietnam_now()
            
            # Notify creator
            creator = db.query(User).filter(User.UserId == document.CreatedByUserId).first()
            NotificationService.create_approval_notification(db, document, creator)
        
        # Create workflow history
        history = DocumentWorkflowHistory(
            DocumentId=document_id,
            ActionId=approve_action.ActionId,
            FromUserId=approver.UserId,
            ToUserId=next_level_user_id if send_to_next_level else None,
            FromWorkflowLevel=approver.role.RoleLevel,
            ToWorkflowLevel=next_user.role.RoleLevel if send_to_next_level and next_user else None,
            Comments=comments,
            PreviousStatusId=old_status_id,
            NewStatusId=document.StatusId,
            ActionAt=vietnam_now()
        )
        db.add(history)
        
        # Deactivate assignment
        db.query(DocumentAssignment).filter(
            DocumentAssignment.DocumentId == document_id,
            DocumentAssignment.IsActive == True
        ).update({"IsActive": False, "CompletedAt": vietnam_now()})
        
        db.commit()
        db.refresh(document)
        
        return document
    
    @staticmethod
    def reject_document(
        db: Session,
        document_id: int,
        comments: str,
        rejector: User
    ) -> Document:
        """Reject document"""
        document = db.query(Document).filter(Document.DocumentId == document_id).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        if document.CurrentHandlerUserId != rejector.UserId:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not the current handler of this document"
            )
        
        reject_action = db.query(WorkflowAction).filter(
            WorkflowAction.ActionCode == "REJECT"
        ).first()
        
        rejected_status = db.query(DocumentStatus).filter(
            DocumentStatus.StatusCode == "REJECTED"
        ).first()
        
        old_status_id = document.StatusId
        document.StatusId = rejected_status.StatusId
        document.RejectedAt = vietnam_now()
        document.CompletedAt = vietnam_now()
        document.UpdatedAt = vietnam_now()
        
        # Create workflow history
        history = DocumentWorkflowHistory(
            DocumentId=document_id,
            ActionId=reject_action.ActionId,
            FromUserId=rejector.UserId,
            FromWorkflowLevel=rejector.role.RoleLevel,
            Comments=comments,
            PreviousStatusId=old_status_id,
            NewStatusId=rejected_status.StatusId,
            ActionAt=vietnam_now()
        )
        db.add(history)
        
        # Deactivate assignment
        db.query(DocumentAssignment).filter(
            DocumentAssignment.DocumentId == document_id,
            DocumentAssignment.IsActive == True
        ).update({"IsActive": False, "CompletedAt": vietnam_now()})
        
        db.commit()
        db.refresh(document)
        
        # Notify creator
        creator = db.query(User).filter(User.UserId == document.CreatedByUserId).first()
        NotificationService.create_rejection_notification(db, document, creator, comments)
        
        return document
    
    @staticmethod
    def request_revision(
        db: Session,
        document_id: int,
        send_back_to_user_id: int,
        comments: str,
        requester: User
    ) -> Document:
        """Request revision"""
        document = db.query(Document).filter(Document.DocumentId == document_id).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        if document.CurrentHandlerUserId != requester.UserId:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not the current handler of this document"
            )
        
        target_user = db.query(User).filter(User.UserId == send_back_to_user_id).first()
        if not target_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target user not found"
            )
        
        revision_action = db.query(WorkflowAction).filter(
            WorkflowAction.ActionCode == "REQUEST_REVISION"
        ).first()
        
        revision_status = db.query(DocumentStatus).filter(
            DocumentStatus.StatusCode == "REVISION_REQUESTED"
        ).first()
        
        old_status_id = document.StatusId
        document.StatusId = revision_status.StatusId
        document.CurrentHandlerUserId = send_back_to_user_id
        document.CurrentWorkflowLevel = target_user.role.RoleLevel
        document.UpdatedAt = vietnam_now()
        
        # Create workflow history
        history = DocumentWorkflowHistory(
            DocumentId=document_id,
            ActionId=revision_action.ActionId,
            FromUserId=requester.UserId,
            ToUserId=send_back_to_user_id,
            FromWorkflowLevel=requester.role.RoleLevel,
            ToWorkflowLevel=target_user.role.RoleLevel,
            Comments=comments,
            PreviousStatusId=old_status_id,
            NewStatusId=revision_status.StatusId,
            ActionAt=vietnam_now()
        )
        db.add(history)
        
        # Deactivate old assignment
        db.query(DocumentAssignment).filter(
            DocumentAssignment.DocumentId == document_id,
            DocumentAssignment.IsActive == True
        ).update({"IsActive": False, "CompletedAt": vietnam_now()})
        
        # Create new assignment
        assignment = DocumentAssignment(
            DocumentId=document_id,
            AssignedToUserId=send_back_to_user_id,
            AssignedByUserId=requester.UserId,
            WorkflowLevel=target_user.role.RoleLevel,
            IsActive=True,
            DueDate=document.DueDate,
            AssignedAt=vietnam_now()
        )
        db.add(assignment)
        
        db.commit()
        db.refresh(document)
        
        # Notify target user
        NotificationService.create_revision_notification(
            db, document, target_user, comments, requested_by=requester
        )

        return document