from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.document import (
    DocumentCreate, DocumentUpdate, DocumentResponse, DocumentWithDetails,
    DocumentListResponse, DocumentVersionResponse, CommentCreate, CommentResponse,
    DocumentCategoryResponse, DocumentStatusResponse
)
from app.services.document_service import DocumentService
from app.services.file_service import FileService
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.document import DocumentComment
from app.utils.datetime_utils import vietnam_now
import json

router = APIRouter()

@router.post("/", response_model=DocumentWithDetails, status_code=status.HTTP_201_CREATED)
async def create_document(
    title: str = Form(...),
    description: Optional[str] = Form(None),
    category_id: int = Form(...),
    priority: int = Form(2),
    due_date: Optional[str] = Form(None),
    create_new: bool = Form(False),  # True = tạo mới, False = upload
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create new document with file upload or create new blank Word document
    Only assistants can create documents

    Parameters:
    - create_new: True to create a new blank Word document, False to upload existing file
    - file: Required if create_new is False
    """
    if current_user.role.RoleLevel != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only assistants can create documents"
        )

    # Generate document number first (needed for file creation)
    doc_number = DocumentService.generate_document_number(db)

    # Handle file based on create_new flag
    if create_new:
        # Create new blank Word document
        file_path, file_name, file_size = FileService.create_blank_word_document(
            department_id=current_user.DepartmentId,
            document_number=doc_number,
            title=title
        )
        file_extension = ".docx"
    else:
        # Upload existing file
        if not file:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is required when not creating new document"
            )

        file_path, file_name, file_size = await FileService.save_file(
            file,
            current_user.DepartmentId,
            doc_number
        )
        file_extension = "." + file.filename.split(".")[-1]

    # Parse due_date if provided
    from datetime import datetime
    parsed_due_date = None
    if due_date:
        try:
            parsed_due_date = datetime.fromisoformat(due_date)
        except:
            pass

    # Create document data
    document_data = DocumentCreate(
        Title=title,
        Description=description,
        CategoryId=category_id,
        Priority=priority,
        DueDate=parsed_due_date
    )

    # Create document
    document = DocumentService.create_document(
        db=db,
        document_data=document_data,
        file_name=file_name,
        file_extension=file_extension,
        file_path=file_path,
        file_size=file_size,
        user=current_user
    )

    return document

@router.get("/")
def get_documents(
    status_filter: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get documents for current user
    Filtered based on user role and permissions
    """
    documents, total = DocumentService.get_user_documents(
        db=db,
        user=current_user,
        status_filter=status_filter,
        page=page,
        page_size=page_size
    )

    total_pages = (total + page_size - 1) // page_size

    # Helper function to build user info
    def build_user_info(user):
        if not user:
            return None
        return {
            "UserId": user.UserId,
            "Username": user.Username,
            "FullName": user.FullName,
            "Email": user.Email,
            "RoleId": user.RoleId,
            "role": {"RoleName": user.role.RoleName} if user.role else None,
            "DepartmentId": user.DepartmentId,
            "department": {"DepartmentName": user.department.DepartmentName} if user.department else None
        }

    # Build response with user info for each document
    from app.schemas.document import DocumentWithDetails
    items_with_users = []
    for doc in documents:
        doc_dict = DocumentWithDetails.model_validate(doc).model_dump()
        doc_dict["created_by"] = build_user_info(doc.creator)
        doc_dict["current_handler"] = build_user_info(doc.current_handler)
        items_with_users.append(doc_dict)

    return {
        "items": items_with_users,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }

@router.get("/{document_id}")
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get document details by ID
    Returns document with created_by and current_handler user info
    """
    document = DocumentService.get_document_by_id(db, document_id)

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # Check permissions
    if (document.DepartmentId != current_user.DepartmentId and
        current_user.role.RoleLevel < 4):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this document"
        )

    # Manually construct response with user info
    from app.schemas.document import DocumentWithDetails

    # Build created_by user info
    created_by = None
    if document.creator:
        created_by = {
            "UserId": document.creator.UserId,
            "Username": document.creator.Username,
            "FullName": document.creator.FullName,
            "Email": document.creator.Email,
            "RoleId": document.creator.RoleId,
            "role": {"RoleName": document.creator.role.RoleName} if document.creator.role else None,
            "DepartmentId": document.creator.DepartmentId,
            "department": {"DepartmentName": document.creator.department.DepartmentName} if document.creator.department else None
        }

    # Build current_handler user info
    current_handler = None
    if document.current_handler:
        current_handler = {
            "UserId": document.current_handler.UserId,
            "Username": document.current_handler.Username,
            "FullName": document.current_handler.FullName,
            "Email": document.current_handler.Email,
            "RoleId": document.current_handler.RoleId,
            "role": {"RoleName": document.current_handler.role.RoleName} if document.current_handler.role else None,
            "DepartmentId": document.current_handler.DepartmentId,
            "department": {"DepartmentName": document.current_handler.department.DepartmentName} if document.current_handler.department else None
        }

    # Use Pydantic to serialize the document, then add user info
    doc_dict = DocumentWithDetails.model_validate(document).model_dump()
    doc_dict["created_by"] = created_by
    doc_dict["current_handler"] = current_handler

    return doc_dict

@router.put("/{document_id}", response_model=DocumentWithDetails)
def update_document(
    document_id: int,
    document_data: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update document details
    """
    document = DocumentService.update_document(
        db=db,
        document_id=document_id,
        document_data=document_data,
        user=current_user
    )
    
    return document

@router.post("/{document_id}/versions", response_model=DocumentVersionResponse)
async def create_document_version(
    document_id: int,
    change_description: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create new version of document
    """
    document = DocumentService.get_document_by_id(db, document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check if user can edit
    if document.CurrentHandlerUserId != current_user.UserId:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not the current handler of this document"
        )
    
    # Save new file
    file_path, file_name, file_size = await FileService.save_file(
        file,
        current_user.DepartmentId,
        document.DocumentNumber
    )
    
    # Create new version
    version = DocumentService.create_new_version(
        db=db,
        document_id=document_id,
        file_name=file_name,
        file_path=file_path,
        file_size=file_size,
        change_description=change_description,
        user=current_user
    )
    
    return version

@router.get("/{document_id}/versions", response_model=List[DocumentVersionResponse])
def get_document_versions(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all versions of a document
    """
    versions = DocumentService.get_document_versions(db, document_id)
    return versions

@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    version_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Download document file
    """
    document = DocumentService.get_document_by_id(db, document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check permissions
    if (document.DepartmentId != current_user.DepartmentId and 
        current_user.role.RoleLevel < 4):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to download this document"
        )
    
    file_path = FileService.get_file_path(document.FilePath)
    
    return FileResponse(
        path=file_path,
        filename=document.FileName,
        media_type='application/octet-stream'
    )

@router.post("/{document_id}/comments", response_model=CommentResponse)
def add_comment(
    document_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Add comment to document
    """
    document = DocumentService.get_document_by_id(db, document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    comment = DocumentComment(
        DocumentId=document_id,
        UserId=current_user.UserId,
        CommentText=comment_data.CommentText,
        ParentCommentId=comment_data.ParentCommentId,
        IsResolved=False,
        CreatedAt=vietnam_now()
    )
    
    db.add(comment)
    db.commit()
    db.refresh(comment)
    
    return comment

@router.get("/{document_id}/comments", response_model=List[CommentResponse])
def get_comments(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all comments for a document
    """
    comments = db.query(DocumentComment).filter(
        DocumentComment.DocumentId == document_id
    ).order_by(DocumentComment.CreatedAt.desc()).all()
    
    return comments

@router.get("/categories/list", response_model=List[DocumentCategoryResponse])
def get_categories(db: Session = Depends(get_db)):
    """
    Get all document categories
    """
    categories = DocumentService.get_categories(db)
    return categories

@router.get("/statuses/list", response_model=List[DocumentStatusResponse])
def get_statuses(db: Session = Depends(get_db)):
    """
    Get all document statuses
    """
    statuses = DocumentService.get_statuses(db)
    return statuses