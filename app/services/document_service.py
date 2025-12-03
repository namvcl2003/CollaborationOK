from typing import Optional, List, Tuple
from datetime import datetime
from app.utils.datetime_utils import vietnam_now
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, and_
from fastapi import HTTPException, status
from app.models.document import Document, DocumentVersion, DocumentCategory, DocumentStatus
from app.models.user import User
from app.schemas.document import DocumentCreate, DocumentUpdate

class DocumentService:
    @staticmethod
    def generate_document_number(db: Session) -> str:
        """Generate unique document number: DOC-YYYYMMDD-XXXX"""
        today = datetime.now().strftime("%Y%m%d")
        prefix = f"DOC-{today}"
        
        # Get last document number for today
        last_doc = db.query(Document).filter(
            Document.DocumentNumber.like(f"{prefix}%")
        ).order_by(Document.DocumentNumber.desc()).first()
        
        if last_doc:
            last_num = int(last_doc.DocumentNumber.split("-")[-1])
            new_num = last_num + 1
        else:
            new_num = 1
        
        return f"{prefix}-{new_num:04d}"
    
    @staticmethod
    def create_document(
        db: Session,
        document_data: DocumentCreate,
        file_name: str,
        file_extension: str,
        file_path: str,
        file_size: int,
        user: User
    ) -> Document:
        """Create new document"""
        # Get draft status
        draft_status = db.query(DocumentStatus).filter(
            DocumentStatus.StatusCode == "DRAFT"
        ).first()
        
        if not draft_status:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Draft status not found"
            )
        
        # Generate document number
        doc_number = DocumentService.generate_document_number(db)
        
        # Create document
        document = Document(
            DocumentNumber=doc_number,
            Title=document_data.Title,
            Description=document_data.Description,
            CategoryId=document_data.CategoryId,
            StatusId=draft_status.StatusId,
            CreatedByUserId=user.UserId,
            CurrentHandlerUserId=user.UserId,
            CurrentWorkflowLevel=user.role.RoleLevel,
            FileName=file_name,
            FileExtension=file_extension,
            FilePath=file_path,
            FileSize=file_size,
            DepartmentId=user.DepartmentId,
            Priority=document_data.Priority,
            DueDate=document_data.DueDate,
            CreatedAt=vietnam_now(),
            UpdatedAt=vietnam_now()
        )
        
        db.add(document)
        db.flush()
        
        # Create initial version
        version = DocumentVersion(
            DocumentId=document.DocumentId,
            VersionNumber=1,
            FileName=file_name,
            FilePath=file_path,
            FileSize=file_size,
            CreatedByUserId=user.UserId,
            ChangeDescription="Phiên bản khởi tạo",
            IsCurrentVersion=True,
            CreatedAt=vietnam_now()
        )
        
        db.add(version)
        db.commit()
        db.refresh(document)
        
        return document
    
    @staticmethod
    def get_document_by_id(db: Session, document_id: int) -> Optional[Document]:
        """Get document by ID with relationships"""
        from app.models.user import User
        return db.query(Document).options(
            joinedload(Document.category),
            joinedload(Document.status),
            joinedload(Document.creator).joinedload(User.role),
            joinedload(Document.creator).joinedload(User.department),
            joinedload(Document.current_handler).joinedload(User.role),
            joinedload(Document.current_handler).joinedload(User.department),
            joinedload(Document.versions)
        ).filter(Document.DocumentId == document_id).first()
    
    @staticmethod
    def get_user_documents(
        db: Session,
        user: User,
        status_filter: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Document], int]:
        """Get documents for user based on their role"""
        from app.models.user import User as UserModel
        query = db.query(Document).options(
            joinedload(Document.category),
            joinedload(Document.status),
            joinedload(Document.creator).joinedload(UserModel.role),
            joinedload(Document.creator).joinedload(UserModel.department),
            joinedload(Document.current_handler).joinedload(UserModel.role),
            joinedload(Document.current_handler).joinedload(UserModel.department)
        ).filter(Document.DepartmentId == user.DepartmentId)
        
        # Filter based on user role
        if user.role.RoleLevel < 3:  # Not manager
            query = query.filter(
                or_(
                    Document.CreatedByUserId == user.UserId,
                    Document.CurrentHandlerUserId == user.UserId
                )
            )
        
        # Apply status filter
        if status_filter:
            status = db.query(DocumentStatus).filter(
                DocumentStatus.StatusCode == status_filter
            ).first()
            if status:
                query = query.filter(Document.StatusId == status.StatusId)
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        documents = query.order_by(
            Document.Priority,
            Document.CreatedAt.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()
        
        return documents, total
    
    @staticmethod
    def update_document(
        db: Session,
        document_id: int,
        document_data: DocumentUpdate,
        user: User
    ) -> Document:
        """Update document"""
        document = DocumentService.get_document_by_id(db, document_id)
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Check permissions
        if document.CreatedByUserId != user.UserId and user.role.RoleLevel < 3:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this document"
            )
        
        # Update fields
        update_data = document_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(document, field, value)
        
        document.UpdatedAt = vietnam_now()
        db.commit()
        db.refresh(document)
        
        return document
    
    @staticmethod
    def create_new_version(
        db: Session,
        document_id: int,
        file_name: str,
        file_path: str,
        file_size: int,
        change_description: str,
        user: User
    ) -> DocumentVersion:
        """Create new document version"""
        document = DocumentService.get_document_by_id(db, document_id)
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Get next version number
        max_version = db.query(DocumentVersion).filter(
            DocumentVersion.DocumentId == document_id
        ).count()
        
        next_version = max_version + 1
        
        # Mark all previous versions as not current
        db.query(DocumentVersion).filter(
            DocumentVersion.DocumentId == document_id,
            DocumentVersion.IsCurrentVersion == True
        ).update({"IsCurrentVersion": False})
        
        # Create new version
        version = DocumentVersion(
            DocumentId=document_id,
            VersionNumber=next_version,
            FileName=file_name,
            FilePath=file_path,
            FileSize=file_size,
            CreatedByUserId=user.UserId,
            ChangeDescription=change_description,
            IsCurrentVersion=True,
            CreatedAt=vietnam_now()
        )
        
        db.add(version)
        
        # Update document file info
        document.FileName = file_name
        document.FilePath = file_path
        document.FileSize = file_size
        document.UpdatedAt = vietnam_now()
        
        db.commit()
        db.refresh(version)
        
        return version
    
    @staticmethod
    def get_document_versions(db: Session, document_id: int) -> List[DocumentVersion]:
        """Get all versions of a document with creator info"""
        return db.query(DocumentVersion).options(
            joinedload(DocumentVersion.created_by)
        ).filter(
            DocumentVersion.DocumentId == document_id
        ).order_by(DocumentVersion.VersionNumber.desc()).all()
    
    @staticmethod
    def get_categories(db: Session) -> List[DocumentCategory]:
        """Get all active document categories"""
        return db.query(DocumentCategory).filter(
            DocumentCategory.IsActive == True
        ).all()
    
    @staticmethod
    def get_statuses(db: Session) -> List[DocumentStatus]:
        """Get all document statuses"""
        return db.query(DocumentStatus).order_by(
            DocumentStatus.DisplayOrder
        ).all()