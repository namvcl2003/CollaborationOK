from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from app.database import get_db
from app.models.user import User, Role, Department
from app.schemas.user import UserWithDetails, UserProfileUpdateRequest, UserCreateRequest, UserUpdateRequest
from app.api.deps import get_current_active_user, require_role
from app.services.file_service import FileService
from app.core.security import get_password_hash, verify_password
from app.utils.datetime_utils import vietnam_now
from pathlib import Path

router = APIRouter()

@router.get("/me", response_model=UserWithDetails)
def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy thông tin profile của user hiện tại
    """
    return current_user

@router.put("/me/profile")
async def update_current_user_profile(
    full_name: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    current_password: Optional[str] = Form(None),
    new_password: Optional[str] = Form(None),
    profile_picture: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Cập nhật thông tin profile của user hiện tại
    Cho phép cập nhật: full_name, email, password, profile_picture
    """
    # Update full name
    if full_name:
        current_user.FullName = full_name

    # Update email (check uniqueness)
    if email and email != current_user.Email:
        existing_user = db.query(User).filter(
            User.Email == email,
            User.UserId != current_user.UserId
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã được sử dụng"
            )
        current_user.Email = email

    # Update password
    if new_password:
        if not current_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Vui lòng nhập mật khẩu hiện tại"
            )
        # Verify current password
        if not verify_password(current_password, current_user.PasswordHash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mật khẩu hiện tại không đúng"
            )
        # Set new password
        current_user.PasswordHash = get_password_hash(new_password)

    # Update profile picture
    if profile_picture:
        # Validate file is an image
        file_ext = Path(profile_picture.filename).suffix.lower()
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.gif']

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chỉ chấp nhận file ảnh: .jpg, .jpeg, .png, .gif"
            )

        # Validate file size (5MB)
        content = await profile_picture.read()
        if len(content) > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Kích thước ảnh không được vượt quá 5MB"
            )

        # Save profile picture
        try:
            # Create avatars directory
            base_storage = FileService.get_base_storage_path()
            avatars_dir = base_storage / "avatars"
            avatars_dir.mkdir(parents=True, exist_ok=True)

            # Generate filename
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_filename = f"user_{current_user.UserId}_{timestamp}{file_ext}"
            file_path = avatars_dir / safe_filename

            # Save file
            with open(file_path, "wb") as buffer:
                buffer.write(content)

            # Delete old profile picture if exists
            if current_user.ProfilePicture:
                try:
                    old_path = base_storage / current_user.ProfilePicture
                    if old_path.exists():
                        old_path.unlink()
                except Exception as e:
                    print(f"Error deleting old profile picture: {str(e)}")

            # Update user profile picture path (relative path)
            relative_path = f"avatars/{safe_filename}"
            current_user.ProfilePicture = relative_path

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Không thể lưu ảnh đại diện: {str(e)}"
            )

    # Update timestamp
    current_user.UpdatedAt = vietnam_now()

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Cập nhật thông tin thành công",
        "user": {
            "UserId": current_user.UserId,
            "Username": current_user.Username,
            "Email": current_user.Email,
            "FullName": current_user.FullName,
            "ProfilePicture": current_user.ProfilePicture,
            "RoleId": current_user.RoleId,
            "DepartmentId": current_user.DepartmentId
        }
    }

@router.delete("/me/profile-picture")
def delete_profile_picture(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Xóa ảnh đại diện của user hiện tại
    """
    if not current_user.ProfilePicture:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không có ảnh đại diện để xóa"
        )

    # Delete file
    try:
        base_storage = FileService.get_base_storage_path()
        file_path = base_storage / current_user.ProfilePicture
        if file_path.exists():
            file_path.unlink()
    except Exception as e:
        print(f"Error deleting profile picture: {str(e)}")

    # Update database
    current_user.ProfilePicture = None
    current_user.UpdatedAt = vietnam_now()
    db.commit()

    return {"message": "Đã xóa ảnh đại diện"}


# ============================================================================
# ADMIN ENDPOINTS - User Management
# ============================================================================

@router.get("/")
def get_all_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(2))  # Requires at least level 2 (Phó phòng)
):
    """
    Lấy danh sách tất cả users với phân trang và tìm kiếm (Admin only)
    """
    query = db.query(User).options(
        joinedload(User.role),
        joinedload(User.department)
    )

    # Search filter
    if search:
        search_filter = or_(
            User.FullName.ilike(f"%{search}%"),
            User.Username.ilike(f"%{search}%"),
            User.Email.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)

    # Count total
    total = query.count()

    # Pagination
    users = query.order_by(User.CreatedAt.desc()).offset((page - 1) * page_size).limit(page_size).all()

    # Format response
    users_list = []
    for user in users:
        users_list.append({
            "UserId": user.UserId,
            "Username": user.Username,
            "Email": user.Email,
            "FullName": user.FullName,
            "ProfilePicture": user.ProfilePicture,
            "RoleId": user.RoleId,
            "RoleName": user.role.RoleName if user.role else None,
            "RoleLevel": user.role.RoleLevel if user.role else None,
            "DepartmentId": user.DepartmentId,
            "DepartmentName": user.department.DepartmentName if user.department else None,
            "IsActive": user.IsActive,
            "LastLoginAt": user.LastLoginAt,
            "CreatedAt": user.CreatedAt,
        })

    return {
        "users": users_list,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size
    }


@router.get("/{user_id}", response_model=UserWithDetails)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(2))
):
    """
    Lấy thông tin chi tiết một user (Admin only)
    """
    user = db.query(User).options(
        joinedload(User.role),
        joinedload(User.department)
    ).filter(User.UserId == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    return user


@router.post("/")
def create_user(
    user_data: UserCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(2))
):
    """
    Tạo user mới (Admin only)
    """
    # Check if username exists
    existing_user = db.query(User).filter(User.Username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập đã tồn tại"
        )

    # Check if email exists
    if user_data.email:
        existing_email = db.query(User).filter(User.Email == user_data.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã được sử dụng"
            )

    # Create new user
    new_user = User(
        Username=user_data.username,
        Email=user_data.email,
        PasswordHash=get_password_hash(user_data.password),
        FullName=user_data.full_name,
        RoleId=user_data.role_id,
        DepartmentId=user_data.department_id,
        IsActive=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "Tạo người dùng thành công",
        "user_id": new_user.UserId
    }


@router.put("/{user_id}")
def update_user(
    user_id: int,
    user_data: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(2))
):
    """
    Cập nhật thông tin user (Admin only)
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    # Update email (check uniqueness)
    if user_data.email and user_data.email != user.Email:
        existing_email = db.query(User).filter(
            User.Email == user_data.email,
            User.UserId != user_id
        ).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email đã được sử dụng"
            )
        user.Email = user_data.email

    # Update other fields
    if user_data.full_name is not None:
        user.FullName = user_data.full_name

    if user_data.role_id is not None:
        user.RoleId = user_data.role_id

    if user_data.department_id is not None:
        user.DepartmentId = user_data.department_id

    if user_data.password:
        user.PasswordHash = get_password_hash(user_data.password)

    if user_data.is_active is not None:
        user.IsActive = user_data.is_active

    user.UpdatedAt = vietnam_now()
    db.commit()

    return {"message": "Cập nhật người dùng thành công"}


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(2))
):
    """
    Xóa user (soft delete - set IsActive = False) (Admin only)
    """
    # Prevent self-deletion
    if user_id == current_user.UserId:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể xóa chính mình"
        )

    user = db.query(User).filter(User.UserId == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    user.IsActive = False
    user.UpdatedAt = vietnam_now()
    db.commit()

    return {"message": "Xóa người dùng thành công"}


@router.patch("/{user_id}/activate")
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(2))
):
    """
    Kích hoạt lại user (set IsActive = True) (Admin only)
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    user.IsActive = True
    user.UpdatedAt = vietnam_now()
    db.commit()

    return {"message": "Kích hoạt người dùng thành công"}


@router.get("/roles/list")
def get_roles(db: Session = Depends(get_db)):
    """
    Lấy danh sách tất cả roles
    """
    roles = db.query(Role).order_by(Role.RoleLevel.desc()).all()
    return [
        {
            "RoleId": role.RoleId,
            "RoleName": role.RoleName,
            "RoleLevel": role.RoleLevel,
            "Description": role.Description
        }
        for role in roles
    ]


@router.get("/departments/list")
def get_departments(db: Session = Depends(get_db)):
    """
    Lấy danh sách tất cả departments
    """
    departments = db.query(Department).filter(Department.IsActive == True).all()
    return [
        {
            "DepartmentId": dept.DepartmentId,
            "DepartmentName": dept.DepartmentName,
            "DepartmentCode": dept.DepartmentCode,
            "Description": dept.Description
        }
        for dept in departments
    ]
