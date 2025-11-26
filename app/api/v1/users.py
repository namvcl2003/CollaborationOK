# from typing import List
# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from app.database import get_db
# from app.schemas.user import UserResponse, UserWithDetails, UserCreate, UserUpdate
# from app.models.user import User, Role, Department
# from app.api.deps import get_current_active_user, require_role
# from app.core.security import get_password_hash

# router = APIRouter()

# @router.get("/me", response_model=UserWithDetails)
# def get_current_user(
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get current user details
#     """
#     return current_user

# @router.get("/department", response_model=List[UserWithDetails])
# def get_department_users(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get all users in current user's department
#     """
#     users = db.query(User).filter(
#         User.DepartmentId == current_user.DepartmentId,
#         User.IsActive == True
#     ).all()
    
#     return users

# @router.get("/by-role/{role_level}", response_model=List[UserWithDetails])
# def get_users_by_role(
#     role_level: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get users by role level in current department
#     """
#     users = db.query(User).join(Role).filter(
#         User.DepartmentId == current_user.DepartmentId,
#         Role.RoleLevel == role_level,
#         User.IsActive == True
#     ).all()
    
#     return users

# @router.get("/higher-level", response_model=List[UserWithDetails])
# def get_higher_level_users(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get users with higher role level than current user in same department
#     Used for submitting documents
#     """
#     users = db.query(User).join(Role).filter(
#         User.DepartmentId == current_user.DepartmentId,
#         Role.RoleLevel > current_user.role.RoleLevel,
#         User.IsActive == True
#     ).all()
    
#     return users

# @router.get("/lower-level", response_model=List[UserWithDetails])
# def get_lower_level_users(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get users with lower role level than current user in same department
#     Used for requesting revisions
#     """
#     users = db.query(User).join(Role).filter(
#         User.DepartmentId == current_user.DepartmentId,
#         Role.RoleLevel < current_user.role.RoleLevel,
#         User.IsActive == True
#     ).all()
    
#     return users

# @router.get("/{user_id}", response_model=UserWithDetails)
# def get_user(
#     user_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """
#     Get user by ID
#     """
#     user = db.query(User).filter(User.UserId == user_id).first()
    
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="User not found"
#         )
    
#     # Only allow viewing users in same department or if admin
#     if (user.DepartmentId != current_user.DepartmentId and 
#         current_user.role.RoleLevel < 4):
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="Not authorized to view this user"
#         )
    
#     return user

# # Admin endpoints
# @router.post("/", response_model=UserWithDetails, status_code=status.HTTP_201_CREATED)
# def create_user(
#     user_data: UserCreate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(require_role(4))  # Admin only
# ):
#     """
#     Create new user (Admin only)
#     """
#     # Check if username or email already exists
#     existing = db.query(User).filter(
#         (User.Username == user_data.Username) | (User.Email == user_data.Email)
#     ).first()
    
#     if existing:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Username or email already registered"
#         )
    
#     # Create user
#     user = User(
#         Username=user_data.Username,
#         Email=user_data.Email,
#         PasswordHash=get_password_hash(user_data.Password),
#         FullName=user_data.FullName,
#         RoleId=user_data.RoleId,
#         DepartmentId=user_data.DepartmentId,
#         IsActive=True
#     )
    
#     db.add(user)
#     db.commit()
#     db.refresh(user)
    
#     return user

# @router.put("/{user_id}", response_model=UserWithDetails)
# def update_user(
#     user_id: int,
#     user_data: UserUpdate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(require_role(4))  # Admin only
# ):
#     """
#     Update user (Admin only)
#     """
#     user = db.query(User).filter(User.UserId == user_id).first()
    
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="User not found"
#         )
    
#     # Update fields
#     update_data = user_data.dict(exclude_unset=True)
#     for field, value in update_data.items():
#         setattr(user, field, value)
    
#     db.commit()
#     db.refresh(user)
    
#     return user

# @router.delete("/{user_id}")
# def deactivate_user(
#     user_id: int,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(require_role(4))  # Admin only
# ):
#     """
#     Deactivate user (Admin only)
#     """
#     user = db.query(User).filter(User.UserId == user_id).first()
    
#     if not user:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="User not found"
#         )
    
#     user.IsActive = False
#     db.commit()
    
#     return {"message": "User deactivated successfully"}

# @router.get("/roles/list", response_model=List)
# def get_roles(db: Session = Depends(get_db)):
#     """
#     Get all roles
#     """
#     roles = db.query(Role).all()
#     return roles

# @router.get("/departments/list", response_model=List)
# def get_departments(db: Session = Depends(get_db)):
#     """
#     Get all departments
#     """
#     departments = db.query(Department).filter(Department.IsActive == True).all()
#     return departments

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserResponse, UserWithDetails, UserCreate, UserUpdate
from app.models.user import User, Role, Department
from app.api.deps import get_current_active_user, require_role
from app.core.security import get_password_hash

router = APIRouter()

@router.get("/me", response_model=UserWithDetails)
def get_current_user(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current user details
    """
    return current_user

@router.get("/department", response_model=List[UserWithDetails])
def get_department_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all users in current user's department
    """
    users = db.query(User).filter(
        User.DepartmentId == current_user.DepartmentId,
        User.IsActive == True
    ).all()
    
    return users

@router.get("/by-role/{role_level}", response_model=List[UserWithDetails])
def get_users_by_role(
    role_level: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get users by role level in current department
    """
    users = db.query(User).join(Role).filter(
        User.DepartmentId == current_user.DepartmentId,
        Role.RoleLevel == role_level,
        User.IsActive == True
    ).all()
    
    return users

@router.get("/higher-level", response_model=List[UserWithDetails])
def get_higher_level_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get users with higher role level than current user in same department
    Used for submitting documents
    """
    users = db.query(User).join(Role).filter(
        User.DepartmentId == current_user.DepartmentId,
        Role.RoleLevel > current_user.role.RoleLevel,
        User.IsActive == True
    ).all()
    
    return users

@router.get("/lower-level", response_model=List[UserWithDetails])
def get_lower_level_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get users with lower role level than current user in same department
    Used for requesting revisions
    """
    users = db.query(User).join(Role).filter(
        User.DepartmentId == current_user.DepartmentId,
        Role.RoleLevel < current_user.role.RoleLevel,
        User.IsActive == True
    ).all()
    
    return users

@router.get("/{user_id}", response_model=UserWithDetails)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get user by ID
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Only allow viewing users in same department or if admin
    if (user.DepartmentId != current_user.DepartmentId and 
        current_user.role.RoleLevel < 4):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user"
        )
    
    return user

# Admin endpoints
@router.post("/", response_model=UserWithDetails, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(4))  # Admin only
):
    """
    Create new user (Admin only)
    """
    # Check if username or email already exists
    existing = db.query(User).filter(
        (User.Username == user_data.Username) | (User.Email == user_data.Email)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    # Create user
    user = User(
        Username=user_data.Username,
        Email=user_data.Email,
        PasswordHash=get_password_hash(user_data.Password),
        FullName=user_data.FullName,
        RoleId=user_data.RoleId,
        DepartmentId=user_data.DepartmentId,
        IsActive=True
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user

@router.put("/{user_id}", response_model=UserWithDetails)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(4))  # Admin only
):
    """
    Update user (Admin only)
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    update_data = user_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return user

@router.delete("/{user_id}")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(4))  # Admin only
):
    """
    Deactivate user (Admin only)
    """
    user = db.query(User).filter(User.UserId == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.IsActive = False
    db.commit()
    
    return {"message": "User deactivated successfully"}

@router.get("/roles/list")
def get_roles(db: Session = Depends(get_db)):
    """
    Get all roles
    """
    roles = db.query(Role).all()
    # Convert to dict để có thể serialize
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
    Get all departments
    """
    departments = db.query(Department).filter(Department.IsActive == True).all()
    # Convert to dict để có thể serialize
    return [
        {
            "DepartmentId": dept.DepartmentId,
            "DepartmentName": dept.DepartmentName,
            "DepartmentCode": dept.DepartmentCode,
            "ManagerUserId": dept.ManagerUserId,
            "ViceManagerUserId": dept.ViceManagerUserId,
            "Description": dept.Description,
            "IsActive": dept.IsActive
        }
        for dept in departments
    ]