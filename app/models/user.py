from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Role(Base):
    __tablename__ = "Roles"
    
    RoleId = Column(Integer, primary_key=True, index=True)
    RoleName = Column(String(50), unique=True, nullable=False)
    RoleLevel = Column(Integer, nullable=False)  # 1: Trợ lý, 2: Phó phòng, 3: Trưởng phòng
    Description = Column(String(255))
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    UpdatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), onupdate=func.getdate())
    
    users = relationship("User", back_populates="role")

class Department(Base):
    __tablename__ = "Departments"
    
    DepartmentId = Column(Integer, primary_key=True, index=True)
    DepartmentName = Column(String(255), nullable=False)
    DepartmentCode = Column(String(50), unique=True, nullable=False)
    ManagerUserId = Column(Integer, ForeignKey("Users.UserId"))
    ViceManagerUserId = Column(Integer, ForeignKey("Users.UserId"))
    Description = Column(String(500))
    IsActive = Column(Boolean, default=True)
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    UpdatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), onupdate=func.getdate())
    
    users = relationship("User", back_populates="department", foreign_keys="[User.DepartmentId]")

class User(Base):
    __tablename__ = "Users"
    
    UserId = Column(Integer, primary_key=True, index=True)
    Username = Column(String(100), unique=True, nullable=False, index=True)
    Email = Column(String(255), unique=True, nullable=False, index=True)
    PasswordHash = Column(String(255), nullable=False)
    FullName = Column(String(255), nullable=False)
    ProfilePicture = Column(String(500), nullable=True)  # Đường dẫn đến ảnh đại diện
    RoleId = Column(Integer, ForeignKey("Roles.RoleId"), nullable=False)
    DepartmentId = Column(Integer, ForeignKey("Departments.DepartmentId"))
    IsActive = Column(Boolean, default=True, index=True)
    LastLoginAt = Column(DateTime(timezone=True))
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    UpdatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), onupdate=func.getdate())
    
    role = relationship("Role", back_populates="users")
    department = relationship("Department", back_populates="users", foreign_keys=[DepartmentId])
    created_documents = relationship("Document", back_populates="creator", foreign_keys="[Document.CreatedByUserId]")
    refresh_tokens = relationship("RefreshToken", back_populates="user")
    # collabora_sessions = relationship("CollaboraSession", back_populates="user")

class RefreshToken(Base):
    __tablename__ = "RefreshTokens"
    
    TokenId = Column(Integer, primary_key=True, index=True)
    UserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False)
    Token = Column(String(500), unique=True, nullable=False)
    ExpiresAt = Column(DateTime(timezone=True), nullable=False)
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    RevokedAt = Column(DateTime(timezone=True))
    IsRevoked = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="refresh_tokens")