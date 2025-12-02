from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, BigInteger, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class DocumentCategory(Base):
    __tablename__ = "DocumentCategories"
    
    CategoryId = Column(Integer, primary_key=True, index=True)
    CategoryName = Column(String(255), nullable=False)
    CategoryCode = Column(String(50), unique=True, nullable=False)
    Description = Column(String(500))
    IsActive = Column(Boolean, default=True)
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    UpdatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), onupdate=func.getdate())
    
    documents = relationship("Document", back_populates="category")

class DocumentStatus(Base):
    __tablename__ = "DocumentStatuses"
    
    StatusId = Column(Integer, primary_key=True, index=True)
    StatusName = Column(String(100), unique=True, nullable=False)
    StatusCode = Column(String(50), unique=True, nullable=False)
    Description = Column(String(255))
    DisplayOrder = Column(Integer, default=0)
    
    documents = relationship("Document", back_populates="status")

class Document(Base):
    __tablename__ = "Documents"
    
    DocumentId = Column(Integer, primary_key=True, index=True)
    DocumentNumber = Column(String(100), unique=True, nullable=False, index=True)
    Title = Column(String(500), nullable=False)
    Description = Column(Text)
    CategoryId = Column(Integer, ForeignKey("DocumentCategories.CategoryId"), nullable=False)
    StatusId = Column(Integer, ForeignKey("DocumentStatuses.StatusId"), nullable=False)
    
    CreatedByUserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False)
    CurrentHandlerUserId = Column(Integer, ForeignKey("Users.UserId"))
    CurrentWorkflowLevel = Column(Integer, default=1)  # 1: Trợ lý, 2: Phó phòng, 3: Trưởng phòng
    
    FileName = Column(String(255), nullable=False)
    FileExtension = Column(String(10), nullable=False)
    FilePath = Column(String(1000), nullable=False)
    FileSize = Column(BigInteger)
    CollaboraFileId = Column(String(255))
    
    DepartmentId = Column(Integer, ForeignKey("Departments.DepartmentId"), nullable=False)
    Priority = Column(Integer, default=2)  # 1: High, 2: Medium, 3: Low
    DueDate = Column(DateTime(timezone=True))
    
    SubmittedAt = Column(DateTime(timezone=True))
    ApprovedAt = Column(DateTime(timezone=True))
    RejectedAt = Column(DateTime(timezone=True))
    CompletedAt = Column(DateTime(timezone=True))
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), index=True)
    UpdatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), onupdate=func.getdate())
    
    category = relationship("DocumentCategory", back_populates="documents")
    status = relationship("DocumentStatus", back_populates="documents")
    creator = relationship("User", back_populates="created_documents", foreign_keys=[CreatedByUserId])
    current_handler = relationship("User", foreign_keys=[CurrentHandlerUserId])
    versions = relationship("DocumentVersion", back_populates="document")
    workflow_history = relationship("DocumentWorkflowHistory", back_populates="document")
    comments = relationship("DocumentComment", back_populates="document")
    # collabora_sessions = relationship("CollaboraSession", back_populates="document")
    
class DocumentVersion(Base):
    __tablename__ = "DocumentVersions"
    
    VersionId = Column(Integer, primary_key=True, index=True)
    DocumentId = Column(Integer, ForeignKey("Documents.DocumentId"), nullable=False, index=True)
    VersionNumber = Column(Integer, nullable=False)
    
    FileName = Column(String(255), nullable=False)
    FilePath = Column(String(1000), nullable=False)
    FileSize = Column(BigInteger)
    
    CreatedByUserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False)
    ChangeDescription = Column(Text)
    
    IsCurrentVersion = Column(Boolean, default=False, index=True)
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())

    document = relationship("Document", back_populates="versions")
    created_by = relationship("User", foreign_keys=[CreatedByUserId])
    
class DocumentComment(Base):
    __tablename__ = "DocumentComments"
    
    CommentId = Column(Integer, primary_key=True, index=True)
    DocumentId = Column(Integer, ForeignKey("Documents.DocumentId"), nullable=False, index=True)
    VersionId = Column(Integer, ForeignKey("DocumentVersions.VersionId"))
    UserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False)
    
    CommentText = Column(Text, nullable=False)
    ParentCommentId = Column(Integer, ForeignKey("DocumentComments.CommentId"))
    
    IsResolved = Column(Boolean, default=False, index=True)
    ResolvedByUserId = Column(Integer, ForeignKey("Users.UserId"))
    ResolvedAt = Column(DateTime(timezone=True))
    
    CreatedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    UpdatedAt = Column(DateTime(timezone=True), server_default=func.getdate(), onupdate=func.getdate())
    
    document = relationship("Document", back_populates="comments")

