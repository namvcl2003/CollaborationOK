from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class WorkflowAction(Base):
    __tablename__ = "WorkflowActions"
    
    ActionId = Column(Integer, primary_key=True, index=True)
    ActionName = Column(String(100), unique=True, nullable=False)
    ActionCode = Column(String(50), unique=True, nullable=False)
    Description = Column(String(255))
    
    workflow_history = relationship("DocumentWorkflowHistory", back_populates="action")

class DocumentWorkflowHistory(Base):
    __tablename__ = "DocumentWorkflowHistory"
    
    HistoryId = Column(Integer, primary_key=True, index=True)
    DocumentId = Column(Integer, ForeignKey("Documents.DocumentId"), nullable=False, index=True)
    VersionId = Column(Integer, ForeignKey("DocumentVersions.VersionId"))
    
    ActionId = Column(Integer, ForeignKey("WorkflowActions.ActionId"), nullable=False)
    FromUserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False, index=True)
    ToUserId = Column(Integer, ForeignKey("Users.UserId"), index=True)
    
    FromWorkflowLevel = Column(Integer, nullable=False)
    ToWorkflowLevel = Column(Integer)
    
    Comments = Column(Text)
    
    PreviousStatusId = Column(Integer, ForeignKey("DocumentStatuses.StatusId"))
    NewStatusId = Column(Integer, ForeignKey("DocumentStatuses.StatusId"), nullable=False)
    
    ActionAt = Column(DateTime(timezone=True), server_default=func.getdate(), index=True)
    
    document = relationship("Document", back_populates="workflow_history")
    action = relationship("WorkflowAction", back_populates="workflow_history")

class DocumentAssignment(Base):
    __tablename__ = "DocumentAssignments"

    AssignmentId = Column(Integer, primary_key=True, index=True)
    DocumentId = Column(Integer, ForeignKey("Documents.DocumentId"), nullable=False, index=True)
    AssignedToUserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False, index=True)
    AssignedByUserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False)
    WorkflowLevel = Column(Integer, nullable=False)

    IsActive = Column(Boolean, default=True, index=True)
    DueDate = Column(DateTime(timezone=True))

    AssignedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    CompletedAt = Column(DateTime(timezone=True))

    # Relationships
    document = relationship("Document", foreign_keys=[DocumentId])
    assigned_to = relationship("User", foreign_keys=[AssignedToUserId])
    assigned_by = relationship("User", foreign_keys=[AssignedByUserId])

class CollaboraSession(Base):
    __tablename__ = "CollaboraSessions"
    
    SessionId = Column(Integer, primary_key=True, index=True)
    DocumentId = Column(Integer, ForeignKey("Documents.DocumentId"), nullable=False, index=True)
    VersionId = Column(Integer, ForeignKey("DocumentVersions.VersionId"))
    UserId = Column(Integer, ForeignKey("Users.UserId"), nullable=False, index=True)
    
    CollaboraAccessToken = Column(String(500))
    CollaboraSessionId = Column(String(255))
    
    StartedAt = Column(DateTime(timezone=True), server_default=func.getdate())
    EndedAt = Column(DateTime(timezone=True))
    LastActivityAt = Column(DateTime(timezone=True), server_default=func.getdate())
    IsActive = Column(Boolean, default=True, index=True)
    
    AccessMode = Column(String(50))  # Edit, View, Review
    IpAddress = Column(String(50))
    UserAgent = Column(String(500))