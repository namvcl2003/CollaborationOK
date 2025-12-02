
# from typing import List, Optional
# from fastapi import APIRouter, Depends, HTTPException, status, Query
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.models.user import User, Role, Department
# from app.api.deps import get_current_active_user
# from app.core.security import get_password_hash

# router = APIRouter()

# # ============================================================================
# # 1. BASIC USER INFO
# # ============================================================================

# @router.get("/me")
# def get_current_user_info(current_user: User = Depends(get_current_active_user)):
#     """
#     Lấy thông tin user hiện tại
#     """
#     return {
#         "UserId": current_user.UserId,
#         "Username": current_user.Username,
#         "Email": current_user.Email,
#         "FullName": current_user.FullName,
#         "RoleId": current_user.RoleId,
#         "RoleName": current_user.role.RoleName,
#         "DepartmentId": current_user.DepartmentId,
#         "DepartmentName": current_user.department.DepartmentName if current_user.department else None,
#         "IsActive": current_user.IsActive
#     }


# # ============================================================================
# # 2. LOOKUP DATA - Roles & Departments
# # ============================================================================

# @router.get("/roles")
# def get_roles(db: Session = Depends(get_db)):
#     """
#     Lấy danh sách roles
#     """
#     roles = db.query(Role).all()
#     return [
#         {
#             "RoleId": r.RoleId,
#             "RoleName": r.RoleName,
#             "RoleLevel": r.RoleLevel
#         }
#         for r in roles
#     ]


# @router.get("/departments")
# def get_departments(db: Session = Depends(get_db)):
#     """
#     Lấy danh sách departments
#     """
#     departments = db.query(Department).filter(Department.IsActive == True).all()
#     return [
#         {
#             "DepartmentId": d.DepartmentId,
#             "DepartmentName": d.DepartmentName,
#             "DepartmentCode": d.DepartmentCode
#         }
#         for d in departments
#     ]


# # ============================================================================
# # 3. LIST ALL USERS (Admin only)
# # ============================================================================

# @router.get("/")
# def list_users(
#     page: int = Query(1, ge=1),
#     page_size: int = Query(20, ge=1, le=100),
#     search: Optional[str] = None,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Lấy danh sách users (Admin hoặc user trong cùng department)
#     """
#     # Query base
#     query = db.query(User)
    
#     # Nếu không phải admin, chỉ thấy users trong department
#     if current_user.role.RoleLevel < 4:
#         query = query.filter(User.DepartmentId == current_user.DepartmentId)
    
#     # Search
#     if search:
#         query = query.filter(
#             (User.Username.contains(search)) |
#             (User.FullName.contains(search)) |
#             (User.Email.contains(search))
#         )
    
#     # Count total
#     total = query.count()
    
#     # Pagination
#     users = query.offset((page - 1) * page_size).limit(page_size).all()
    
#     return {
#         "total": total,
#         "page": page,
#         "page_size": page_size,
#         "users": [
#             {
#                 "UserId": u.UserId,
#                 "Username": u.Username,
#                 "Email": u.Email,
#                 "FullName": u.FullName,
#                 "RoleName": u.role.RoleName,
#                 "DepartmentName": u.department.DepartmentName if u.department else None,
#                 "IsActive": u.IsActive
#             }
#             for u in users
#         ]
#     }


# # ============================================================================
# # 4. GET USER BY ID
# # ============================================================================

# @router.get("/{user_id}")
# def get_user_by_id(
#     user_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Xem chi tiết 1 user
#     """
#     user = db.query(User).filter(User.UserId == user_id).first()
    
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
    
#     # Check permission
#     if current_user.role.RoleLevel < 4 and user.DepartmentId != current_user.DepartmentId:
#         raise HTTPException(status_code=403, detail="Not authorized")
    
#     return {
#         "UserId": user.UserId,
#         "Username": user.Username,
#         "Email": user.Email,
#         "FullName": user.FullName,
#         "RoleId": user.RoleId,
#         "RoleName": user.role.RoleName,
#         "DepartmentId": user.DepartmentId,
#         "DepartmentName": user.department.DepartmentName if user.department else None,
#         "IsActive": user.IsActive,
#         "CreatedAt": user.CreatedAt.isoformat() if hasattr(user, 'CreatedAt') and user.CreatedAt else None
#     }


# # ============================================================================
# # 5. CREATE USER (Admin only)
# # ============================================================================

# @router.post("/")
# def create_user(
#     username: str,
#     password: str,
#     email: str,
#     full_name: str,
#     role_id: int,
#     department_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Tạo user mới (Admin only)
#     """
#     # Check admin
#     if current_user.role.RoleLevel < 4:
#         raise HTTPException(status_code=403, detail="Admin only")
    
#     # Check existing
#     if db.query(User).filter(User.Username == username).first():
#         raise HTTPException(status_code=400, detail="Username already exists")
    
#     if db.query(User).filter(User.Email == email).first():
#         raise HTTPException(status_code=400, detail="Email already exists")
    
#     # Create
#     user = User(
#         Username=username,
#         Email=email,
#         PasswordHash=get_password_hash(password),
#         FullName=full_name,
#         RoleId=role_id,
#         DepartmentId=department_id,
#         IsActive=True
#     )
    
#     db.add(user)
#     db.commit()
#     db.refresh(user)
    
#     return {
#         "message": "User created",
#         "UserId": user.UserId
#     }


# # ============================================================================
# # 6. UPDATE USER (Admin only)
# # ============================================================================

# @router.put("/{user_id}")
# def update_user(
#     user_id: int,
#     email: Optional[str] = None,
#     full_name: Optional[str] = None,
#     role_id: Optional[int] = None,
#     department_id: Optional[int] = None,
#     is_active: Optional[bool] = None,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Cập nhật user (Admin only)
#     """
#     # Check admin
#     if current_user.role.RoleLevel < 4:
#         raise HTTPException(status_code=403, detail="Admin only")
    
#     user = db.query(User).filter(User.UserId == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
    
#     # Update fields
#     if email:
#         user.Email = email
#     if full_name:
#         user.FullName = full_name
#     if role_id:
#         user.RoleId = role_id
#     if department_id:
#         user.DepartmentId = department_id
#     if is_active is not None:
#         user.IsActive = is_active
    
#     db.commit()
    
#     return {"message": "User updated"}


# # ============================================================================
# # 7. DELETE USER (Admin only)
# # ============================================================================

# @router.delete("/{user_id}")
# def delete_user(
#     user_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Xóa user (soft delete - set IsActive = False)
#     """
#     # Check admin
#     if current_user.role.RoleLevel < 4:
#         raise HTTPException(status_code=403, detail="Admin only")
    
#     user = db.query(User).filter(User.UserId == user_id).first()
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
    
#     # Soft delete
#     user.IsActive = False
#     db.commit()
    
#     return {"message": "User deleted"}


# # ============================================================================
# # 8. HELPER ENDPOINTS - Cho workflow
# # ============================================================================

# @router.get("/department/members")
# def get_department_members(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Lấy users trong cùng department (để submit document)
#     """
#     users = db.query(User).filter(
#         User.DepartmentId == current_user.DepartmentId,
#         User.IsActive == True
#     ).all()
    
#     return [
#         {
#             "UserId": u.UserId,
#             "FullName": u.FullName,
#             "RoleName": u.role.RoleName,
#             "RoleLevel": u.role.RoleLevel
#         }
#         for u in users
#     ]


# @router.get("/department/managers")
# def get_department_managers(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Lấy managers trong department (để submit document)
#     """
#     users = db.query(User).join(Role).filter(
#         User.DepartmentId == current_user.DepartmentId,
#         Role.RoleLevel > current_user.role.RoleLevel,
#         User.IsActive == True
#     ).all()
    
#     return [
#         {
#             "UserId": u.UserId,
#             "FullName": u.FullName,
#             "RoleName": u.role.RoleName,
#             "RoleLevel": u.role.RoleLevel
#         }
#         for u in users
#     ]


"""
File: app/api/v1/users.py
CỰC KỲ ĐƠN GIẢN - Chỉ CRUD, không phân quyền
Frontend tự lo việc ẩn/hiện
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Role, Department
from app.api.deps import get_current_active_user
from app.core.security import get_password_hash
from app.schemas.user import UserCreateRequest, UserUpdateRequest

router = APIRouter()

# ============================================================================
# QUAN TRỌNG: Các routes cụ thể phải đặt TRƯỚC routes có path parameters
# Nếu không, FastAPI sẽ match /{user_id} trước và báo lỗi 422
# ============================================================================

# ============================================================================
# 1. WORKFLOW HELPER ENDPOINTS - Phải đặt đầu tiên
# ============================================================================

@router.get("/me")
def get_me(current_user: User = Depends(get_current_active_user)):
    """
    Lấy thông tin user hiện tại
    """
    return {
        "UserId": current_user.UserId,
        "Username": current_user.Username,
        "Email": current_user.Email,
        "FullName": current_user.FullName,
        "RoleId": current_user.RoleId,
        "RoleName": current_user.role.RoleName,
        "RoleLevel": current_user.role.RoleLevel,
        "DepartmentId": current_user.DepartmentId,
        "DepartmentName": current_user.department.DepartmentName if current_user.department else None,
        "IsActive": current_user.IsActive
    }


@router.get("/me/info")
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """
    LẤY THÔNG TIN USER ĐANG LOGIN
    """
    return {
        "UserId": current_user.UserId,
        "Username": current_user.Username,
        "Email": current_user.Email,
        "FullName": current_user.FullName,
        "RoleId": current_user.RoleId,
        "RoleName": current_user.role.RoleName,
        "RoleLevel": current_user.role.RoleLevel,
        "DepartmentId": current_user.DepartmentId,
        "DepartmentName": current_user.department.DepartmentName if current_user.department else None,
        "IsActive": current_user.IsActive
    }


@router.get("/department")
def get_department_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy tất cả users trong cùng department
    Dùng để chọn người nhận khi submit document
    """
    users = db.query(User).filter(
        User.DepartmentId == current_user.DepartmentId,
        User.IsActive == True
    ).all()

    return [
        {
            "UserId": u.UserId,
            "Username": u.Username,
            "FullName": u.FullName,
            "Email": u.Email,
            "RoleId": u.RoleId,
            "RoleName": u.role.RoleName,
            "RoleLevel": u.role.RoleLevel,
            "DepartmentId": u.DepartmentId,
            "DepartmentName": u.department.DepartmentName if u.department else None
        }
        for u in users
    ]


@router.get("/higher-level")
def get_higher_level_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy users có RoleLevel cao hơn user hiện tại trong cùng department
    Dùng khi submit document lên cấp trên
    """
    users = db.query(User).join(Role).filter(
        User.DepartmentId == current_user.DepartmentId,
        Role.RoleLevel > current_user.role.RoleLevel,
        User.IsActive == True
    ).all()

    return [
        {
            "UserId": u.UserId,
            "Username": u.Username,
            "FullName": u.FullName,
            "Email": u.Email,
            "RoleId": u.RoleId,
            "RoleName": u.role.RoleName,
            "RoleLevel": u.role.RoleLevel,
            "DepartmentId": u.DepartmentId,
            "DepartmentName": u.department.DepartmentName if u.department else None
        }
        for u in users
    ]


@router.get("/lower-level")
def get_lower_level_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy users có RoleLevel thấp hơn user hiện tại trong cùng department
    Dùng khi trả document xuống cấp dưới
    """
    users = db.query(User).join(Role).filter(
        User.DepartmentId == current_user.DepartmentId,
        Role.RoleLevel < current_user.role.RoleLevel,
        User.IsActive == True
    ).all()

    return [
        {
            "UserId": u.UserId,
            "Username": u.Username,
            "FullName": u.FullName,
            "Email": u.Email,
            "RoleId": u.RoleId,
            "RoleName": u.role.RoleName,
            "RoleLevel": u.role.RoleLevel,
            "DepartmentId": u.DepartmentId,
            "DepartmentName": u.department.DepartmentName if u.department else None
        }
        for u in users
    ]


@router.get("/by-role/{role_level}")
def get_users_by_role(
    role_level: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Lấy users theo RoleLevel trong cùng department
    """
    users = db.query(User).join(Role).filter(
        User.DepartmentId == current_user.DepartmentId,
        Role.RoleLevel == role_level,
        User.IsActive == True
    ).all()

    return [
        {
            "UserId": u.UserId,
            "Username": u.Username,
            "FullName": u.FullName,
            "Email": u.Email,
            "RoleId": u.RoleId,
            "RoleName": u.role.RoleName,
            "RoleLevel": u.role.RoleLevel,
            "DepartmentId": u.DepartmentId,
            "DepartmentName": u.department.DepartmentName if u.department else None
        }
        for u in users
    ]


@router.get("/roles/list")
def get_roles(db: Session = Depends(get_db)):
    """
    LẤY TẤT CẢ ROLES - Không cần login
    Dùng cho dropdown khi tạo/sửa user
    """
    roles = db.query(Role).order_by(Role.RoleLevel).all()
    return [
        {
            "RoleId": r.RoleId,
            "RoleName": r.RoleName,
            "RoleLevel": r.RoleLevel
        }
        for r in roles
    ]


@router.get("/departments/list")
def get_departments(db: Session = Depends(get_db)):
    """
    LẤY TẤT CẢ DEPARTMENTS - Không cần login
    Dùng cho dropdown khi tạo/sửa user
    """
    departments = db.query(Department).filter(Department.IsActive == True).order_by(Department.DepartmentName).all()
    return [
        {
            "DepartmentId": d.DepartmentId,
            "DepartmentName": d.DepartmentName,
            "DepartmentCode": d.DepartmentCode
        }
        for d in departments
    ]


# ============================================================================
# 2. LẤY DANH SÁCH USERS
# ============================================================================

@router.get("/")
def get_all_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    LẤY DANH SÁCH USERS
    - Admin (level 4): Xem tất cả users trong hệ thống
    - Department Manager (level 3): Chỉ xem users trong phòng ban của mình
    - Các level khác: Không được phép truy cập (frontend sẽ handle)
    """
    query = db.query(User)

    # Nếu không phải admin, chỉ thấy users trong department
    if current_user.role.RoleLevel < 4:
        query = query.filter(User.DepartmentId == current_user.DepartmentId)

    # Search nếu có
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (User.Username.like(search_term)) |
            (User.FullName.like(search_term)) |
            (User.Email.like(search_term))
        )

    # Count
    total = query.count()

    # Get users với ORDER BY (SQL Server yêu cầu)
    users = query.order_by(User.UserId).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "users": [
            {
                "UserId": u.UserId,
                "Username": u.Username,
                "Email": u.Email,
                "FullName": u.FullName,
                "RoleId": u.RoleId,
                "RoleName": u.role.RoleName,
                "RoleLevel": u.role.RoleLevel,
                "DepartmentId": u.DepartmentId,
                "DepartmentName": u.department.DepartmentName if u.department else None,
                "IsActive": u.IsActive
            }
            for u in users
        ]
    }


# ============================================================================
# 3. LẤY 1 USER - PHẢI ĐẶT SAU CÁC ROUTES CỤ THỂ
# ============================================================================

@router.get("/{user_id}")
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    LẤY THÔNG TIN 1 USER - Ai cũng xem được
    """
    user = db.query(User).filter(User.UserId == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "UserId": user.UserId,
        "Username": user.Username,
        "Email": user.Email,
        "FullName": user.FullName,
        "RoleId": user.RoleId,
        "RoleName": user.role.RoleName,
        "RoleLevel": user.role.RoleLevel,
        "DepartmentId": user.DepartmentId,
        "DepartmentName": user.department.DepartmentName if user.department else None,
        "IsActive": user.IsActive,
        "CreatedAt": user.CreatedAt.isoformat() if hasattr(user, 'CreatedAt') and user.CreatedAt else None
    }


# ============================================================================
# 3. TẠO USER MỚI - KHÔNG PHÂN QUYỀN
# ============================================================================

@router.post("/")
def create_user(
    user_data: UserCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    TẠO USER MỚI - Ai login cũng tạo được
    Frontend tự quyết định ai được thấy nút "Tạo user"
    """
    # Check username đã tồn tại chưa
    if db.query(User).filter(User.Username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username đã tồn tại")

    # Check email đã tồn tại chưa
    if db.query(User).filter(User.Email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email đã tồn tại")

    # Tạo user mới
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
        "success": True,
        "message": "Tạo user thành công",
        "user": {
            "UserId": new_user.UserId,
            "Username": new_user.Username,
            "Email": new_user.Email,
            "FullName": new_user.FullName,
            "RoleId": new_user.RoleId,
            "DepartmentId": new_user.DepartmentId
        }
    }


# ============================================================================
# 4. CẬP NHẬT USER - KHÔNG PHÂN QUYỀN
# ============================================================================

@router.put("/{user_id}")
def update_user(
    user_id: int,
    user_data: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    CẬP NHẬT USER - Ai login cũng sửa được
    Frontend tự quyết định ai được thấy nút "Sửa"
    """
    user = db.query(User).filter(User.UserId == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")

    # Update các field nếu được truyền vào
    if user_data.email is not None:
        # Check email mới đã tồn tại chưa (trừ email của chính user này)
        existing = db.query(User).filter(
            User.Email == user_data.email,
            User.UserId != user_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email đã được sử dụng")
        user.Email = user_data.email

    if user_data.full_name is not None:
        user.FullName = user_data.full_name

    if user_data.role_id is not None:
        user.RoleId = user_data.role_id

    if user_data.department_id is not None:
        user.DepartmentId = user_data.department_id

    if user_data.is_active is not None:
        user.IsActive = user_data.is_active

    if user_data.password is not None:
        user.PasswordHash = get_password_hash(user_data.password)

    db.commit()
    db.refresh(user)

    return {
        "success": True,
        "message": "Cập nhật user thành công",
        "user": {
            "UserId": user.UserId,
            "Username": user.Username,
            "Email": user.Email,
            "FullName": user.FullName,
            "RoleId": user.RoleId,
            "DepartmentId": user.DepartmentId,
            "IsActive": user.IsActive
        }
    }


# ============================================================================
# 5. XÓA USER (SOFT DELETE) - KHÔNG PHÂN QUYỀN
# ============================================================================

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    XÓA USER (set IsActive = False) - Ai login cũng xóa được
    Frontend tự quyết định ai được thấy nút "Xóa"
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")
    
    # Soft delete - chỉ set IsActive = False
    user.IsActive = False
    db.commit()
    
    return {
        "success": True,
        "message": f"Đã xóa user {user.Username}"
    }


# ============================================================================
# 6. KÍCH HOẠT LẠI USER - KHÔNG PHÂN QUYỀN
# ============================================================================

@router.patch("/{user_id}/activate")
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    KÍCH HOẠT LẠI USER đã bị xóa
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")
    
    user.IsActive = True
    db.commit()
    
    return {
        "success": True,
        "message": f"Đã kích hoạt lại user {user.Username}"
    }
