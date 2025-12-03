from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.workflow import (
    SubmitDocumentRequest, ApproveDocumentRequest,
    RejectDocumentRequest, RequestRevisionRequest,
    WorkflowHistoryResponse, DocumentAssignmentResponse
)
from app.schemas.document import DocumentWithDetails
from app.services.workflow_service import WorkflowService
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.workflow import DocumentWorkflowHistory, DocumentAssignment

router = APIRouter()

@router.post("/{document_id}/submit", response_model=DocumentWithDetails)
def submit_document(
    document_id: int,
    submit_data: SubmitDocumentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Submit document to next approval level
    """
    document = WorkflowService.submit_document(
        db=db,
        document_id=document_id,
        to_user_id=submit_data.ToUserId,
        comments=submit_data.Comments,
        from_user=current_user
    )
    
    return document

@router.post("/{document_id}/approve", response_model=DocumentWithDetails)
def approve_document(
    document_id: int,
    approve_data: ApproveDocumentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Approve document
    Can optionally send to next level or complete approval
    """
    if current_user.role.RoleLevel < 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers can approve documents"
        )
    
    document = WorkflowService.approve_document(
        db=db,
        document_id=document_id,
        comments=approve_data.Comments,
        send_to_next_level=approve_data.SendToNextLevel,
        next_level_user_id=approve_data.NextLevelUserId,
        approver=current_user
    )
    
    return document

@router.post("/{document_id}/reject", response_model=DocumentWithDetails)
def reject_document(
    document_id: int,
    reject_data: RejectDocumentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Reject document
    """
    if current_user.role.RoleLevel < 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers can reject documents"
        )
    
    document = WorkflowService.reject_document(
        db=db,
        document_id=document_id,
        comments=reject_data.Comments,
        rejector=current_user
    )
    
    return document

@router.post("/{document_id}/request-revision", response_model=DocumentWithDetails)
def request_revision(
    document_id: int,
    revision_data: RequestRevisionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Request revision on document
    Send back to lower level for changes
    """
    if current_user.role.RoleLevel < 2:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only managers can request revisions"
        )
    
    document = WorkflowService.request_revision(
        db=db,
        document_id=document_id,
        send_back_to_user_id=revision_data.SendBackToUserId,
        comments=revision_data.Comments,
        requester=current_user
    )
    
    return document

@router.get("/{document_id}/history", response_model=List[WorkflowHistoryResponse])
def get_workflow_history(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get workflow history for document
    """
    from sqlalchemy.orm import joinedload
    
    history = db.query(DocumentWorkflowHistory).options(
        joinedload(DocumentWorkflowHistory.action)
    ).filter(
        DocumentWorkflowHistory.DocumentId == document_id
    ).order_by(DocumentWorkflowHistory.ActionAt.desc()).all()
    
    # Convert to response format with user objects
    result = []
    for h in history:
        from_user = db.query(User).filter(User.UserId == h.FromUserId).first()
        to_user = db.query(User).filter(User.UserId == h.ToUserId).first() if h.ToUserId else None

        from app.models.document import DocumentStatus
        prev_status = db.query(DocumentStatus).filter(
            DocumentStatus.StatusId == h.PreviousStatusId
        ).first() if h.PreviousStatusId else None

        new_status = db.query(DocumentStatus).filter(
            DocumentStatus.StatusId == h.NewStatusId
        ).first()

        # Import the WorkflowUserResponse schema
        from app.schemas.workflow import WorkflowUserResponse

        result.append(WorkflowHistoryResponse(
            HistoryId=h.HistoryId,
            DocumentId=h.DocumentId,
            Action=h.action.ActionCode,  # Changed to match frontend expectation
            FromUserId=h.FromUserId,
            from_user=WorkflowUserResponse.from_orm(from_user) if from_user else None,
            ToUserId=h.ToUserId,
            to_user=WorkflowUserResponse.from_orm(to_user) if to_user else None,
            FromWorkflowLevel=h.FromWorkflowLevel,
            ToWorkflowLevel=h.ToWorkflowLevel,
            Comments=h.Comments,
            PreviousStatusName=prev_status.StatusName if prev_status else None,
            NewStatusName=new_status.StatusName if new_status else None,
            CreatedAt=h.ActionAt  # Changed field name to match frontend
        ))

    return result

@router.get("/assignments/my", response_model=List[DocumentAssignmentResponse])
def get_my_assignments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current user's active assignments with full document and user details
    """
    from sqlalchemy.orm import joinedload
    from app.models.document import Document, DocumentStatus

    assignments = db.query(DocumentAssignment).options(
        joinedload(DocumentAssignment.document).joinedload(Document.status),
        joinedload(DocumentAssignment.assigned_by)
    ).filter(
        DocumentAssignment.AssignedToUserId == current_user.UserId,
        DocumentAssignment.IsActive == True
    ).order_by(DocumentAssignment.AssignedAt.desc()).all()

    return assignments