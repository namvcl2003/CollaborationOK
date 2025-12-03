# from fastapi import APIRouter, Depends, HTTPException, status, Request
# from fastapi.responses import JSONResponse, StreamingResponse, Response
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.services.collabora_service import CollaboraService
# from app.services.document_service import DocumentService
# from app.api.deps import get_current_active_user
# from app.models.user import User
# from datetime import datetime
from app.utils.datetime_utils import vietnam_now
# import os

# router = APIRouter()

# @router.get("/{document_id}/editor-url")
# def get_editor_url(
#     document_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get Collabora Online editor URL for document
#     """
#     document = DocumentService.get_document_by_id(db, document_id)
    
#     if not document:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Document not found"
#         )
    
#     # Check permissions
#     if (document.DepartmentId != current_user.DepartmentId and 
#         current_user.role.RoleLevel < 4):
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Not authorized to edit this document"
#         )
    
#     # Determine access mode
#     access_mode = "edit"
#     if document.CurrentHandlerUserId != current_user.UserId:
#         if current_user.role.RoleLevel < 3:
#             access_mode = "view"
    
#     # Check for existing active session
#     existing_session = CollaboraService.get_active_session(
#         db, document_id, current_user.UserId
#     )
    
#     if existing_session:
#         access_token = existing_session.CollaboraAccessToken
#     else:
#         # Create new session
#         session = CollaboraService.create_collabora_session(
#             db, document, current_user, access_mode
#         )
#         access_token = session.CollaboraAccessToken
    
#     # Get Collabora URL
#     editor_url = CollaboraService.get_collabora_url(document, access_token)
    
#     return {
#         "editor_url": editor_url,
#         "access_token": access_token,
#         "access_mode": access_mode,
#         "document_id": document_id,
#         "document_title": document.Title
#     }

# @router.post("/{document_id}/end-session")
# def end_editing_session(
#     document_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """End Collabora editing session"""
#     session = CollaboraService.get_active_session(db, document_id, current_user.UserId)
    
#     if session:
#         CollaboraService.end_session(db, session.SessionId)
#         return {"message": "Session ended successfully"}
    
#     raise HTTPException(
#         status_code=status.HTTP_404_NOT_FOUND,
#         detail="No active session found"
#     )

# # ============================================================================
# # WOPI PROTOCOL ENDPOINTS (Following Microsoft WOPI Standard)
# # ============================================================================

# @router.get("/wopi/files/{file_id}")
# async def wopi_check_file_info(
#     file_id: int,
#     access_token: str,
#     db: Session = Depends(get_db)
# ):
#     """
#     WOPI CheckFileInfo endpoint
    
#     This is called by Collabora to get file metadata
#     Must return JSON with specific keys
    
#     Reference: https://learn.microsoft.com/en-us/microsoft-365/cloud-storage-partner-program/rest/files/checkfileinfo
#     """
#     # Verify token
#     document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
#     if not document_id or document_id != file_id:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid access token"
#         )
    
#     # Get document
#     document = DocumentService.get_document_by_id(db, file_id)
    
#     if not document:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Document not found"
#         )
    
#     # Get user
#     from app.models.user import User
#     user = db.query(User).filter(User.UserId == user_id).first()
    
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="User not found"
#         )
    
#     # Determine permissions
#     can_edit = document.CurrentHandlerUserId == user_id
    
#     # Return WOPI file info (MUST match WOPI spec)
#     return {
#         # Required properties
#         "BaseFileName": document.FileName,
#         "OwnerId": str(document.CreatedByUserId),
#         "Size": document.FileSize or 0,
#         "UserId": str(user_id),
#         "Version": str(document.DocumentId),
        
#         # User properties
#         "UserFriendlyName": user.FullName,
        
#         # User permissions
#         "UserCanWrite": can_edit,
#         "UserCanNotWriteRelative": not can_edit,
        
#         # Host capabilities
#         "SupportsUpdate": True,
#         "SupportsLocks": True,
#         "SupportsGetLock": False,
        
#         # Timestamps
#         "LastModifiedTime": document.UpdatedAt.isoformat() if document.UpdatedAt else vietnam_now().isoformat(),
        
#         # Optional properties
#         "IsAnonymousUser": False,
#         "IsEduUser": False,
#     }

# @router.get("/wopi/files/{file_id}/contents")
# async def wopi_get_file(
#     file_id: int,
#     access_token: str,
#     db: Session = Depends(get_db)
# ):
#     """
#     WOPI GetFile endpoint
    
#     Returns the binary contents of the file
#     Collabora calls this to load the document
    
#     Reference: https://learn.microsoft.com/en-us/microsoft-365/cloud-storage-partner-program/rest/files/getfile
#     """
#     # Verify token
#     document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
#     if not document_id or document_id != file_id:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid access token"
#         )
    
#     # Get document
#     document = DocumentService.get_document_by_id(db, file_id)
    
#     if not document:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Document not found"
#         )
    
#     # Get file path - FIXED: Prevent double-joining paths
#     file_path = document.FilePath
    
#     # Fix duplicate storage path prefix if exists
#     if "D:/DocumentStorage/D:/DocumentStorage" in file_path:
#         file_path = file_path.replace("D:/DocumentStorage/D:/DocumentStorage", "D:/DocumentStorage")
    
#     # Only join with storage path if NOT already absolute
#     if not os.path.isabs(file_path):
#         from app.config import settings
#         file_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
    
#     # Check file exists
#     if not os.path.exists(file_path):
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"File not found: {file_path}"
#         )
    
#     # Stream file contents
#     def iterfile():
#         with open(file_path, "rb") as f:
#             yield from f
    
#     return StreamingResponse(
#         iterfile(),
#         media_type="application/octet-stream",
#         headers={
#             "Content-Disposition": f'attachment; filename="{document.FileName}"',
#             "Content-Type": "application/octet-stream"
#         }
#     )

# @router.post("/wopi/files/{file_id}/contents")
# async def wopi_put_file(
#     file_id: int,
#     access_token: str,
#     request: Request,
#     db: Session = Depends(get_db)
# ):
#     """
#     WOPI PutFile endpoint
    
#     Saves the file contents after editing
#     Collabora POSTs the entire file contents here
    
#     Reference: https://learn.microsoft.com/en-us/microsoft-365/cloud-storage-partner-program/rest/files/putfile
#     """
#     # Verify token
#     document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
#     if not document_id or document_id != file_id:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid access token"
#         )
    
#     # Get document
#     document = DocumentService.get_document_by_id(db, file_id)
    
#     if not document:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Document not found"
#         )
    
#     # Check if user can edit
#     if document.CurrentHandlerUserId != user_id:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="User does not have edit permission"
#         )
    
#     # Read file contents from request body
#     file_contents = await request.body()
    
#     # Get file path - FIXED: Prevent double-joining
#     file_path = document.FilePath
    
#     # Fix duplicate storage path prefix if exists
#     if "D:/DocumentStorage/D:/DocumentStorage" in file_path:
#         file_path = file_path.replace("D:/DocumentStorage/D:/DocumentStorage", "D:/DocumentStorage")
    
#     # Only join with storage path if NOT already absolute
#     if not os.path.isabs(file_path):
#         from app.config import settings
#         file_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
    
#     # Ensure directory exists
#     os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
#     # Save file
#     with open(file_path, "wb") as f:
#         f.write(file_contents)
    
#     # Update document metadata
#     document.FileSize = len(file_contents)
#     document.UpdatedAt = vietnam_now()
#     db.commit()
    
#     # Update session activity
#     session = CollaboraService.get_active_session(db, file_id, user_id)
#     if session:
#         CollaboraService.update_session_activity(db, session.SessionId)
    
#     # Return success response (WOPI spec)
#     return Response(
#         status_code=200,
#         headers={
#             "X-WOPI-ItemVersion": str(document.DocumentId)
#         }
#     )

# @router.post("/wopi/files/{file_id}")
# async def wopi_file_operations(
#     file_id: int,
#     access_token: str,
#     request: Request,
#     db: Session = Depends(get_db)
# ):
#     """
#     WOPI file operations endpoint
    
#     Handles various operations based on X-WOPI-Override header
#     """
#     # Verify token
#     document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
#     if not document_id or document_id != file_id:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid access token"
#         )
    
#     # Get operation from header
#     override = request.headers.get("X-WOPI-Override", "")
    
#     if override == "RENAME_FILE":
#         # Handle rename
#         data = await request.json()
#         new_name = data.get("Name")
        
#         document = DocumentService.get_document_by_id(db, file_id)
#         if document:
#             document.FileName = new_name
#             db.commit()
        
#         return {"Name": new_name}
    
#     # Default response
#     return JSONResponse(
#         content={"status": "success"},
#         status_code=200
#     )



from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse, StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.collabora_service import CollaboraService
from app.services.document_service import DocumentService
from app.services.file_service import FileService
from app.api.deps import get_current_active_user
from app.models.user import User
from datetime import datetime
import os

router = APIRouter()

@router.get("/{document_id}/editor-url")
def get_editor_url(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get Collabora Online editor URL for document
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
            detail="Not authorized to edit this document"
        )
    
    # Determine access mode
    access_mode = "edit"
    if document.CurrentHandlerUserId != current_user.UserId:
        # User is not current handler - view only
        if current_user.role.RoleLevel < 3:
            access_mode = "view"
    
    # Check for existing active session
    existing_session = CollaboraService.get_active_session(
        db, document_id, current_user.UserId
    )
    
    if existing_session:
        access_token = existing_session.CollaboraAccessToken
    else:
        # Create new session
        session = CollaboraService.create_collabora_session(
            db, document, current_user, access_mode
        )
        access_token = session.CollaboraAccessToken
    
    # Get Collabora URL
    editor_url = CollaboraService.get_collabora_url(document, access_token)
    
    return {
        "editor_url": editor_url,
        "access_token": access_token,
        "access_mode": access_mode,
        "document_id": document_id,
        "document_title": document.Title
    }

@router.post("/{document_id}/end-session")
def end_editing_session(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    End Collabora editing session
    """
    session = CollaboraService.get_active_session(db, document_id, current_user.UserId)
    
    if session:
        CollaboraService.end_session(db, session.SessionId)
        return {"message": "Session ended successfully"}
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="No active session found"
    )

# WOPI Protocol Endpoints
@router.get("/wopi/files/{file_id}")
async def wopi_check_file_info(
    file_id: int,
    access_token: str,
    db: Session = Depends(get_db)
):
    """
    WOPI CheckFileInfo endpoint
    Returns file metadata for Collabora Online
    """
    # Verify token
    document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
    if not document_id or document_id != file_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token"
        )
    
    # Get document
    document = DocumentService.get_document_by_id(db, file_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Get user
    from app.models.user import User
    user = db.query(User).filter(User.UserId == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Determine permissions
    can_edit = document.CurrentHandlerUserId == user_id
    
    # Return WOPI file info
    return {
        "BaseFileName": document.FileName,
        "Size": document.FileSize or 0,
        "Version": document.DocumentId,
        "OwnerId": str(document.CreatedByUserId),
        "UserId": str(user_id),
        "UserFriendlyName": user.FullName,
        "UserCanWrite": can_edit,
        "UserCanNotWriteRelative": not can_edit,
        "SupportsUpdate": True,
        "SupportsLocks": True,
        "LastModifiedTime": document.UpdatedAt.isoformat() if document.UpdatedAt else vietnam_now().isoformat()
    }

@router.get("/wopi/files/{file_id}/contents")
async def wopi_get_file(
    file_id: int,
    access_token: str,
    db: Session = Depends(get_db)
):
    """
    WOPI GetFile endpoint
    Returns file contents
    """
    # Verify token
    document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
    if not document_id or document_id != file_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token"
        )
    
    # Get document
    document = DocumentService.get_document_by_id(db, file_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Get file path
    file_path = FileService.get_file_path(document.FilePath)
    
    # Return file contents
    def iterfile():
        with open(file_path, "rb") as f:
            yield from f
    
    return StreamingResponse(
        iterfile(),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{document.FileName}"'
        }
    )

@router.post("/wopi/files/{file_id}/contents")
async def wopi_put_file(
    file_id: int,
    access_token: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    WOPI PutFile endpoint
    Save file contents after editing và tự động tạo version mới
    """
    # Verify token
    document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
    if not document_id or document_id != file_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token"
        )
    
    # Get document
    document = DocumentService.get_document_by_id(db, file_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check if user can edit
    if document.CurrentHandlerUserId != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not have edit permission"
        )
    
    # Get user info
    from app.models.user import User
    user = db.query(User).filter(User.UserId == user_id).first()
    
    # Read file contents
    file_contents = await request.body()
    file_size = len(file_contents)
    
    # Lưu file mới với timestamp để tránh ghi đè
    timestamp = vietnam_now().strftime("%Y%m%d_%H%M%S")
    
    # Tạo tên file mới cho version
    file_name_parts = os.path.splitext(document.FileName)
    new_file_name = f"{file_name_parts[0]}_{timestamp}{file_name_parts[1]}"
    
    # Tạo đường dẫn mới
    file_dir = os.path.dirname(FileService.get_file_path(document.FilePath))
    new_file_path = os.path.join(file_dir, new_file_name)
    
    # Lưu file mới
    with open(new_file_path, "wb") as f:
        f.write(file_contents)
    
    # Tạo version mới trong database
    from app.models.document import DocumentVersion
    
    # Lấy version number tiếp theo
    max_version = db.query(DocumentVersion).filter(
        DocumentVersion.DocumentId == document_id
    ).count()
    next_version = max_version + 1
    
    # Đánh dấu tất cả version cũ là không current
    db.query(DocumentVersion).filter(
        DocumentVersion.DocumentId == document_id,
        DocumentVersion.IsCurrentVersion == True
    ).update({"IsCurrentVersion": False})
    
    # Tạo version mới
    new_version = DocumentVersion(
        DocumentId=document_id,
        VersionNumber=next_version,
        FileName=new_file_name,
        FilePath=new_file_path,
        FileSize=file_size,
        CreatedByUserId=user_id,
        ChangeDescription=f"Chỉnh sửa qua Collabora Online bởi {user.FullName}",
        IsCurrentVersion=True,
        CreatedAt=vietnam_now()
    )
    
    db.add(new_version)
    
    # Cập nhật document với file path mới
    document.FileName = new_file_name
    document.FilePath = new_file_path
    document.FileSize = file_size
    document.UpdatedAt = vietnam_now()
    
    # Log vào workflow history
    from app.models.workflow import WorkflowAction, DocumentWorkflowHistory
    
    edit_action = db.query(WorkflowAction).filter(
        WorkflowAction.ActionCode == "EDIT"
    ).first()
    
    if edit_action:
        workflow_history = DocumentWorkflowHistory(
            DocumentId=document_id,
            VersionId=new_version.VersionId,
            ActionId=edit_action.ActionId,
            FromUserId=user_id,
            ToUserId=user_id,
            FromWorkflowLevel=user.role.RoleLevel,
            ToWorkflowLevel=user.role.RoleLevel,
            Comments=f"Chỉnh sửa file qua Collabora Online - Version {next_version}",
            PreviousStatusId=document.StatusId,
            NewStatusId=document.StatusId,
            ActionAt=vietnam_now()
        )
        db.add(workflow_history)
    
    # Commit tất cả thay đổi
    db.commit()
    db.refresh(new_version)
    
    # Update session activity
    session = CollaboraService.get_active_session(db, file_id, user_id)
    if session:
        CollaboraService.update_session_activity(db, session.SessionId)
        # Cập nhật version trong session
        session.VersionId = new_version.VersionId
        db.commit()
    
    print(f"✅ Đã lưu version {next_version} của document {document_id} bởi user {user.FullName} (ID: {user_id})")
    print(f"   File: {new_file_name}")
    print(f"   Size: {file_size} bytes")
    
    return JSONResponse(
        content={
            "status": "success",
            "version": next_version,
            "saved_by": user.FullName,
            "timestamp": vietnam_now().isoformat()
        },
        status_code=200
    )

@router.post("/wopi/files/{file_id}")
async def wopi_rename_file(
    file_id: int,
    access_token: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    WOPI RenameFile endpoint
    Handle file operations from Collabora
    """
    # Verify token
    document_id, user_id = CollaboraService.verify_wopi_token(access_token)
    
    if not document_id or document_id != file_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token"
        )
    
    # Get the X-WOPI-Override header to determine the operation
    override = request.headers.get("X-WOPI-Override")
    
    if override == "RENAME_FILE":
        # Handle rename operation
        data = await request.json()
        new_name = data.get("Name")
        
        document = DocumentService.get_document_by_id(db, file_id)
        if document:
            document.FileName = new_name
            db.commit()
        
        return {"Name": new_name}
    
    return JSONResponse(
        content={"status": "success"},
        status_code=200
    )

@router.get("/{document_id}/version-history")
def get_version_history(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy lịch sử phiên bản chi tiết của tài liệu
    Bao gồm: ai đã sửa, sửa lúc nào, version number, mô tả thay đổi
    """
    # Kiểm tra quyền truy cập
    document = DocumentService.get_document_by_id(db, document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if (document.DepartmentId != current_user.DepartmentId and 
        current_user.role.RoleLevel < 4):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this document"
        )
    
    # Lấy tất cả versions
    from app.models.document import DocumentVersion
    
    versions = db.query(DocumentVersion).filter(
        DocumentVersion.DocumentId == document_id
    ).order_by(DocumentVersion.VersionNumber.desc()).all()
    
    # Tạo response với thông tin chi tiết
    version_history = []
    
    for version in versions:
        # Lấy thông tin người tạo version
        creator = db.query(User).filter(User.UserId == version.CreatedByUserId).first()
        
        version_info = {
            "version_id": version.VersionId,
            "version_number": version.VersionNumber,
            "file_name": version.FileName,
            "file_size": version.FileSize,
            "file_size_mb": round(version.FileSize / (1024 * 1024), 2) if version.FileSize else 0,
            "created_by": {
                "user_id": version.CreatedByUserId,
                "full_name": creator.FullName if creator else "Unknown",
                "email": creator.Email if creator else "",
                "role": creator.role.RoleName if creator else ""
            },
            "change_description": version.ChangeDescription,
            "is_current_version": version.IsCurrentVersion,
            "created_at": version.CreatedAt.isoformat() if version.CreatedAt else None,
            "created_at_display": version.CreatedAt.strftime("%d/%m/%Y %H:%M:%S") if version.CreatedAt else ""
        }
        
        version_history.append(version_info)
    
    return {
        "document_id": document_id,
        "document_title": document.Title,
        "total_versions": len(version_history),
        "current_version": next((v["version_number"] for v in version_history if v["is_current_version"]), None),
        "versions": version_history
    }

@router.get("/{document_id}/edit-sessions")
def get_edit_sessions(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy lịch sử các phiên chỉnh sửa qua Collabora
    """
    # Kiểm tra quyền truy cập
    document = DocumentService.get_document_by_id(db, document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    if (document.DepartmentId != current_user.DepartmentId and 
        current_user.role.RoleLevel < 4):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this document"
        )
    
    # Lấy tất cả sessions
    from app.models.workflow import CollaboraSession
    
    sessions = db.query(CollaboraSession).filter(
        CollaboraSession.DocumentId == document_id
    ).order_by(CollaboraSession.StartedAt.desc()).all()
    
    # Tạo response
    session_history = []
    
    for session in sessions:
        # Lấy thông tin user
        user = db.query(User).filter(User.UserId == session.UserId).first()
        
        # Tính thời gian session
        duration_seconds = None
        if session.EndedAt:
            duration_seconds = (session.EndedAt - session.StartedAt).total_seconds()
        elif session.IsActive:
            duration_seconds = (vietnam_now() - session.StartedAt).total_seconds()
        
        session_info = {
            "session_id": session.SessionId,
            "user": {
                "user_id": session.UserId,
                "full_name": user.FullName if user else "Unknown",
                "email": user.Email if user else "",
                "role": user.role.RoleName if user else ""
            },
            "access_mode": session.AccessMode,
            "started_at": session.StartedAt.isoformat() if session.StartedAt else None,
            "started_at_display": session.StartedAt.strftime("%d/%m/%Y %H:%M:%S") if session.StartedAt else "",
            "ended_at": session.EndedAt.isoformat() if session.EndedAt else None,
            "ended_at_display": session.EndedAt.strftime("%d/%m/%Y %H:%M:%S") if session.EndedAt else "",
            "last_activity_at": session.LastActivityAt.isoformat() if session.LastActivityAt else None,
            "is_active": session.IsActive,
            "duration_seconds": duration_seconds,
            "duration_minutes": round(duration_seconds / 60, 1) if duration_seconds else None,
            "version_id": session.VersionId,
            "ip_address": session.IpAddress
        }
        
        session_history.append(session_info)
    
    return {
        "document_id": document_id,
        "document_title": document.Title,
        "total_sessions": len(session_history),
        "active_sessions": sum(1 for s in session_history if s["is_active"]),
        "sessions": session_history
    }