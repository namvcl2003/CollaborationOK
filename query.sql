-- =============================================
-- Document Collaboration System Database Schema
-- =============================================

USE master;
GO

-- Create Database
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'DocumentCollaborationDB')
BEGIN
    CREATE DATABASE DocumentCollaborationDB;
END
GO

USE DocumentCollaborationDB;
GO

-- =============================================
-- 1. USERS & AUTHENTICATION
-- =============================================

-- User Roles/Levels
CREATE TABLE Roles (
    RoleId INT PRIMARY KEY IDENTITY(1,1),
    RoleName NVARCHAR(50) NOT NULL UNIQUE,
    RoleLevel INT NOT NULL, -- 1: Trợ lý, 2: Phó phòng, 3: Trưởng phòng
    Description NVARCHAR(255),
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE()
);

-- Users Table
CREATE TABLE Users (
    UserId INT PRIMARY KEY IDENTITY(1,1),
    Username NVARCHAR(100) NOT NULL UNIQUE,
    Email NVARCHAR(255) NOT NULL UNIQUE,
    PasswordHash NVARCHAR(255) NOT NULL,
    FullName NVARCHAR(255) NOT NULL,
    RoleId INT NOT NULL,
    DepartmentId INT,
    IsActive BIT DEFAULT 1,
    LastLoginAt DATETIME2,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE(),
    CONSTRAINT FK_Users_Roles FOREIGN KEY (RoleId) REFERENCES Roles(RoleId)
);

-- Departments
CREATE TABLE Departments (
    DepartmentId INT PRIMARY KEY IDENTITY(1,1),
    DepartmentName NVARCHAR(255) NOT NULL,
    DepartmentCode NVARCHAR(50) NOT NULL UNIQUE,
    ManagerUserId INT,
    ViceManagerUserId INT,
    Description NVARCHAR(500),
    IsActive BIT DEFAULT 1,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE(),
    CONSTRAINT FK_Departments_Manager FOREIGN KEY (ManagerUserId) REFERENCES Users(UserId),
    CONSTRAINT FK_Departments_ViceManager FOREIGN KEY (ViceManagerUserId) REFERENCES Users(UserId)
);

-- Add FK constraint after Departments table is created
ALTER TABLE Users 
ADD CONSTRAINT FK_Users_Departments FOREIGN KEY (DepartmentId) REFERENCES Departments(DepartmentId);

-- Refresh Tokens for JWT
CREATE TABLE RefreshTokens (
    TokenId INT PRIMARY KEY IDENTITY(1,1),
    UserId INT NOT NULL,
    Token NVARCHAR(500) NOT NULL UNIQUE,
    ExpiresAt DATETIME2 NOT NULL,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    RevokedAt DATETIME2,
    IsRevoked BIT DEFAULT 0,
    CONSTRAINT FK_RefreshTokens_Users FOREIGN KEY (UserId) REFERENCES Users(UserId)
);

-- =============================================
-- 2. DOCUMENTS & WORKFLOW
-- =============================================

-- Document Categories
CREATE TABLE DocumentCategories (
    CategoryId INT PRIMARY KEY IDENTITY(1,1),
    CategoryName NVARCHAR(255) NOT NULL,
    CategoryCode NVARCHAR(50) NOT NULL UNIQUE,
    Description NVARCHAR(500),
    IsActive BIT DEFAULT 1,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE()
);

-- Document Status
CREATE TABLE DocumentStatuses (
    StatusId INT PRIMARY KEY IDENTITY(1,1),
    StatusName NVARCHAR(100) NOT NULL UNIQUE, -- Draft, Pending, Approved, Rejected, Revision
    StatusCode NVARCHAR(50) NOT NULL UNIQUE,
    Description NVARCHAR(255),
    DisplayOrder INT DEFAULT 0
);

-- Main Documents Table
CREATE TABLE Documents (
    DocumentId INT PRIMARY KEY IDENTITY(1,1),
    DocumentNumber NVARCHAR(100) NOT NULL UNIQUE, -- Auto-generated: DOC-YYYYMMDD-XXXX
    Title NVARCHAR(500) NOT NULL,
    Description NVARCHAR(MAX),
    CategoryId INT NOT NULL,
    StatusId INT NOT NULL,
    
    -- Creator (usually Assistant)
    CreatedByUserId INT NOT NULL,
    
    -- Current handler
    CurrentHandlerUserId INT,
    
    -- Workflow tracking
    CurrentWorkflowLevel INT DEFAULT 1, -- 1: Assistant, 2: Vice Manager, 3: Manager
    
    -- File information
    FileName NVARCHAR(255) NOT NULL,
    FileExtension NVARCHAR(10) NOT NULL, -- .docx, .xlsx, .pptx
    FilePath NVARCHAR(1000) NOT NULL, -- Physical file path
    FileSize BIGINT, -- in bytes
    CollaboraFileId NVARCHAR(255), -- Collabora Online file identifier
    
    -- Metadata
    DepartmentId INT NOT NULL,
    Priority INT DEFAULT 2, -- 1: High, 2: Medium, 3: Low
    DueDate DATETIME2,
    
    -- Timestamps
    SubmittedAt DATETIME2,
    ApprovedAt DATETIME2,
    RejectedAt DATETIME2,
    CompletedAt DATETIME2,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE(),
    
    CONSTRAINT FK_Documents_Categories FOREIGN KEY (CategoryId) REFERENCES DocumentCategories(CategoryId),
    CONSTRAINT FK_Documents_Statuses FOREIGN KEY (StatusId) REFERENCES DocumentStatuses(StatusId),
    CONSTRAINT FK_Documents_CreatedBy FOREIGN KEY (CreatedByUserId) REFERENCES Users(UserId),
    CONSTRAINT FK_Documents_CurrentHandler FOREIGN KEY (CurrentHandlerUserId) REFERENCES Users(UserId),
    CONSTRAINT FK_Documents_Departments FOREIGN KEY (DepartmentId) REFERENCES Departments(DepartmentId)
);

-- Document Versions (Track all changes)
CREATE TABLE DocumentVersions (
    VersionId INT PRIMARY KEY IDENTITY(1,1),
    DocumentId INT NOT NULL,
    VersionNumber INT NOT NULL, -- 1, 2, 3, ...
    
    -- File information for this version
    FileName NVARCHAR(255) NOT NULL,
    FilePath NVARCHAR(1000) NOT NULL,
    FileSize BIGINT,
    
    -- Who created this version
    CreatedByUserId INT NOT NULL,
    ChangeDescription NVARCHAR(MAX), -- What was changed
    
    -- Version metadata
    IsCurrentVersion BIT DEFAULT 0,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    
    CONSTRAINT FK_DocumentVersions_Documents FOREIGN KEY (DocumentId) REFERENCES Documents(DocumentId),
    CONSTRAINT FK_DocumentVersions_CreatedBy FOREIGN KEY (CreatedByUserId) REFERENCES Users(UserId),
    CONSTRAINT UQ_DocumentVersions_Number UNIQUE (DocumentId, VersionNumber)
);

-- =============================================
-- 3. WORKFLOW & APPROVAL PROCESS
-- =============================================

-- Workflow Actions
CREATE TABLE WorkflowActions (
    ActionId INT PRIMARY KEY IDENTITY(1,1),
    ActionName NVARCHAR(100) NOT NULL UNIQUE, -- Submit, Approve, Reject, RequestRevision, Reassign
    ActionCode NVARCHAR(50) NOT NULL UNIQUE,
    Description NVARCHAR(255)
);

-- Document Workflow History (Audit Trail)
CREATE TABLE DocumentWorkflowHistory (
    HistoryId INT PRIMARY KEY IDENTITY(1,1),
    DocumentId INT NOT NULL,
    VersionId INT,
    
    -- Action details
    ActionId INT NOT NULL,
    FromUserId INT NOT NULL, -- Who performed the action
    ToUserId INT, -- Who receives the document (nullable for rejection)
    
    -- Workflow levels
    FromWorkflowLevel INT NOT NULL, -- 1, 2, or 3
    ToWorkflowLevel INT, -- Target level (null if rejected)
    
    -- Comments and notes
    Comments NVARCHAR(MAX),
    
    -- Status before and after
    PreviousStatusId INT,
    NewStatusId INT NOT NULL,
    
    -- Timestamp
    ActionAt DATETIME2 DEFAULT GETDATE(),
    
    CONSTRAINT FK_WorkflowHistory_Documents FOREIGN KEY (DocumentId) REFERENCES Documents(DocumentId),
    CONSTRAINT FK_WorkflowHistory_Versions FOREIGN KEY (VersionId) REFERENCES DocumentVersions(VersionId),
    CONSTRAINT FK_WorkflowHistory_Actions FOREIGN KEY (ActionId) REFERENCES WorkflowActions(ActionId),
    CONSTRAINT FK_WorkflowHistory_FromUser FOREIGN KEY (FromUserId) REFERENCES Users(UserId),
    CONSTRAINT FK_WorkflowHistory_ToUser FOREIGN KEY (ToUserId) REFERENCES Users(UserId),
    CONSTRAINT FK_WorkflowHistory_PreviousStatus FOREIGN KEY (PreviousStatusId) REFERENCES DocumentStatuses(StatusId),
    CONSTRAINT FK_WorkflowHistory_NewStatus FOREIGN KEY (NewStatusId) REFERENCES DocumentStatuses(StatusId)
);

-- Document Assignments (Current assignments)
CREATE TABLE DocumentAssignments (
    AssignmentId INT PRIMARY KEY IDENTITY(1,1),
    DocumentId INT NOT NULL,
    AssignedToUserId INT NOT NULL,
    AssignedByUserId INT NOT NULL,
    WorkflowLevel INT NOT NULL, -- 1: Assistant, 2: Vice Manager, 3: Manager
    
    -- Status
    IsActive BIT DEFAULT 1, -- Only one active assignment per document
    DueDate DATETIME2,
    
    -- Timestamps
    AssignedAt DATETIME2 DEFAULT GETDATE(),
    CompletedAt DATETIME2,
    
    CONSTRAINT FK_Assignments_Documents FOREIGN KEY (DocumentId) REFERENCES Documents(DocumentId),
    CONSTRAINT FK_Assignments_AssignedTo FOREIGN KEY (AssignedToUserId) REFERENCES Users(UserId),
    CONSTRAINT FK_Assignments_AssignedBy FOREIGN KEY (AssignedByUserId) REFERENCES Users(UserId)
);

-- =============================================
-- 4. COLLABORA INTEGRATION
-- =============================================

-- Collabora Sessions (Track editing sessions)
CREATE TABLE CollaboraSessions (
    SessionId INT PRIMARY KEY IDENTITY(1,1),
    DocumentId INT NOT NULL,
    VersionId INT,
    UserId INT NOT NULL,
    
    -- Collabora specific
    CollaboraAccessToken NVARCHAR(500), -- WOPI access token
    CollaboraSessionId NVARCHAR(255), -- Collabora session identifier
    
    -- Session info
    StartedAt DATETIME2 DEFAULT GETDATE(),
    EndedAt DATETIME2,
    LastActivityAt DATETIME2 DEFAULT GETDATE(),
    IsActive BIT DEFAULT 1,
    
    -- Access info
    AccessMode NVARCHAR(50), -- Edit, View, Review
    IpAddress NVARCHAR(50),
    UserAgent NVARCHAR(500),
    
    CONSTRAINT FK_CollaboraSessions_Documents FOREIGN KEY (DocumentId) REFERENCES Documents(DocumentId),
    CONSTRAINT FK_CollaboraSessions_Versions FOREIGN KEY (VersionId) REFERENCES DocumentVersions(VersionId),
    CONSTRAINT FK_CollaboraSessions_Users FOREIGN KEY (UserId) REFERENCES Users(UserId)
);

-- =============================================
-- 5. COMMENTS & COLLABORATION
-- =============================================

-- Document Comments
CREATE TABLE DocumentComments (
    CommentId INT PRIMARY KEY IDENTITY(1,1),
    DocumentId INT NOT NULL,
    VersionId INT,
    UserId INT NOT NULL,
    
    -- Comment details
    CommentText NVARCHAR(MAX) NOT NULL,
    ParentCommentId INT, -- For nested comments/replies
    
    -- Metadata
    IsResolved BIT DEFAULT 0,
    ResolvedByUserId INT,
    ResolvedAt DATETIME2,
    
    -- Timestamps
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE(),
    
    CONSTRAINT FK_Comments_Documents FOREIGN KEY (DocumentId) REFERENCES Documents(DocumentId),
    CONSTRAINT FK_Comments_Versions FOREIGN KEY (VersionId) REFERENCES DocumentVersions(VersionId),
    CONSTRAINT FK_Comments_Users FOREIGN KEY (UserId) REFERENCES Users(UserId),
    CONSTRAINT FK_Comments_Parent FOREIGN KEY (ParentCommentId) REFERENCES DocumentComments(CommentId),
    CONSTRAINT FK_Comments_ResolvedBy FOREIGN KEY (ResolvedByUserId) REFERENCES Users(UserId)
);

-- =============================================
-- 6. NOTIFICATIONS
-- =============================================

-- Notification Types
CREATE TABLE NotificationTypes (
    NotificationTypeId INT PRIMARY KEY IDENTITY(1,1),
    TypeName NVARCHAR(100) NOT NULL UNIQUE, -- DocumentAssigned, DocumentApproved, DocumentRejected, etc.
    TypeCode NVARCHAR(50) NOT NULL UNIQUE,
    Description NVARCHAR(255)
);

-- Notifications
CREATE TABLE Notifications (
    NotificationId INT PRIMARY KEY IDENTITY(1,1),
    UserId INT NOT NULL, -- Recipient
    NotificationTypeId INT NOT NULL,
    
    -- Related entities
    DocumentId INT,
    CommentId INT,
    
    -- Notification content
    Title NVARCHAR(255) NOT NULL,
    Message NVARCHAR(MAX) NOT NULL,
    Link NVARCHAR(500), -- URL to navigate to
    
    -- Status
    IsRead BIT DEFAULT 0,
    ReadAt DATETIME2,
    
    -- Timestamps
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    
    CONSTRAINT FK_Notifications_Users FOREIGN KEY (UserId) REFERENCES Users(UserId),
    CONSTRAINT FK_Notifications_Types FOREIGN KEY (NotificationTypeId) REFERENCES NotificationTypes(NotificationTypeId),
    CONSTRAINT FK_Notifications_Documents FOREIGN KEY (DocumentId) REFERENCES Documents(DocumentId),
    CONSTRAINT FK_Notifications_Comments FOREIGN KEY (CommentId) REFERENCES DocumentComments(CommentId)
);

-- =============================================
-- 7. AUDIT TRAIL (System-wide logging)
-- =============================================

-- Audit Logs (Track all system actions)
CREATE TABLE AuditLogs (
    AuditId BIGINT PRIMARY KEY IDENTITY(1,1),
    
    -- User and action
    UserId INT,
    ActionType NVARCHAR(100) NOT NULL, -- CREATE, UPDATE, DELETE, LOGIN, LOGOUT, etc.
    EntityType NVARCHAR(100), -- Document, User, Comment, etc.
    EntityId INT, -- ID of the affected entity
    
    -- Details
    ActionDescription NVARCHAR(MAX),
    OldValue NVARCHAR(MAX), -- JSON of old values
    NewValue NVARCHAR(MAX), -- JSON of new values
    
    -- Request info
    IpAddress NVARCHAR(50),
    UserAgent NVARCHAR(500),
    
    -- Timestamp
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    
    CONSTRAINT FK_AuditLogs_Users FOREIGN KEY (UserId) REFERENCES Users(UserId)
);

-- =============================================
-- 8. SYSTEM SETTINGS
-- =============================================

-- System Configuration
CREATE TABLE SystemSettings (
    SettingId INT PRIMARY KEY IDENTITY(1,1),
    SettingKey NVARCHAR(100) NOT NULL UNIQUE,
    SettingValue NVARCHAR(MAX),
    SettingType NVARCHAR(50), -- String, Integer, Boolean, JSON
    Description NVARCHAR(500),
    IsEditable BIT DEFAULT 1,
    CreatedAt DATETIME2 DEFAULT GETDATE(),
    UpdatedAt DATETIME2 DEFAULT GETDATE()
);

-- =============================================
-- 9. INDEXES FOR PERFORMANCE
-- =============================================

-- Users indexes
CREATE INDEX IX_Users_Username ON Users(Username);
CREATE INDEX IX_Users_Email ON Users(Email);
CREATE INDEX IX_Users_RoleId ON Users(RoleId);
CREATE INDEX IX_Users_DepartmentId ON Users(DepartmentId);
CREATE INDEX IX_Users_IsActive ON Users(IsActive);

-- Documents indexes
CREATE INDEX IX_Documents_DocumentNumber ON Documents(DocumentNumber);
CREATE INDEX IX_Documents_StatusId ON Documents(StatusId);
CREATE INDEX IX_Documents_CreatedByUserId ON Documents(CreatedByUserId);
CREATE INDEX IX_Documents_CurrentHandlerUserId ON Documents(CurrentHandlerUserId);
CREATE INDEX IX_Documents_DepartmentId ON Documents(DepartmentId);
CREATE INDEX IX_Documents_CategoryId ON Documents(CategoryId);
CREATE INDEX IX_Documents_CreatedAt ON Documents(CreatedAt);
CREATE INDEX IX_Documents_CurrentWorkflowLevel ON Documents(CurrentWorkflowLevel);

-- DocumentVersions indexes
CREATE INDEX IX_DocumentVersions_DocumentId ON DocumentVersions(DocumentId);
CREATE INDEX IX_DocumentVersions_IsCurrentVersion ON DocumentVersions(IsCurrentVersion);

-- DocumentWorkflowHistory indexes
CREATE INDEX IX_WorkflowHistory_DocumentId ON DocumentWorkflowHistory(DocumentId);
CREATE INDEX IX_WorkflowHistory_FromUserId ON DocumentWorkflowHistory(FromUserId);
CREATE INDEX IX_WorkflowHistory_ToUserId ON DocumentWorkflowHistory(ToUserId);
CREATE INDEX IX_WorkflowHistory_ActionAt ON DocumentWorkflowHistory(ActionAt);

-- DocumentAssignments indexes
CREATE INDEX IX_Assignments_DocumentId ON DocumentAssignments(DocumentId);
CREATE INDEX IX_Assignments_AssignedToUserId ON DocumentAssignments(AssignedToUserId);
CREATE INDEX IX_Assignments_IsActive ON DocumentAssignments(IsActive);

-- CollaboraSessions indexes
CREATE INDEX IX_CollaboraSessions_DocumentId ON CollaboraSessions(DocumentId);
CREATE INDEX IX_CollaboraSessions_UserId ON CollaboraSessions(UserId);
CREATE INDEX IX_CollaboraSessions_IsActive ON CollaboraSessions(IsActive);

-- DocumentComments indexes
CREATE INDEX IX_Comments_DocumentId ON DocumentComments(DocumentId);
CREATE INDEX IX_Comments_UserId ON DocumentComments(UserId);
CREATE INDEX IX_Comments_IsResolved ON DocumentComments(IsResolved);

-- Notifications indexes
CREATE INDEX IX_Notifications_UserId ON Notifications(UserId);
CREATE INDEX IX_Notifications_IsRead ON Notifications(IsRead);
CREATE INDEX IX_Notifications_CreatedAt ON Notifications(CreatedAt);

-- AuditLogs indexes
CREATE INDEX IX_AuditLogs_UserId ON AuditLogs(UserId);
CREATE INDEX IX_AuditLogs_EntityType ON AuditLogs(EntityType);
CREATE INDEX IX_AuditLogs_ActionType ON AuditLogs(ActionType);
CREATE INDEX IX_AuditLogs_CreatedAt ON AuditLogs(CreatedAt);

GO

PRINT 'Database schema created successfully!';


------------------------------------------------------------------------------------------------------------------------------------------




------------------------------------------------------------------------------------------------------------------------------------------

-- =============================================
-- Seed Data for Document Collaboration System
-- =============================================

USE DocumentCollaborationDB;
GO

-- =============================================
-- 1. ROLES
-- =============================================
SET IDENTITY_INSERT Roles ON;

INSERT INTO Roles (RoleId, RoleName, RoleLevel, Description)
VALUES 
    (1, N'Trợ lý', 1, N'Nhân viên trợ lý - soạn thảo văn bản ban đầu'),
    (2, N'Phó phòng', 2, N'Phó trưởng phòng - xem xét và chỉnh sửa văn bản'),
    (3, N'Trưởng phòng', 3, N'Trưởng phòng - phê duyệt cuối cùng'),
    (4, N'Quản trị viên', 4, N'Quản trị hệ thống');

SET IDENTITY_INSERT Roles OFF;

-- =============================================
-- 2. DOCUMENT STATUSES
-- =============================================
SET IDENTITY_INSERT DocumentStatuses ON;

INSERT INTO DocumentStatuses (StatusId, StatusName, StatusCode, Description, DisplayOrder)
VALUES 
    (1, N'Bản thảo', 'DRAFT', N'Văn bản đang được soạn thảo', 1),
    (2, N'Chờ duyệt', 'PENDING', N'Văn bản đã gửi và đang chờ xem xét', 2),
    (3, N'Đang xem xét', 'IN_REVIEW', N'Văn bản đang được xem xét bởi cấp trên', 3),
    (4, N'Yêu cầu chỉnh sửa', 'REVISION_REQUESTED', N'Văn bản cần chỉnh sửa theo yêu cầu', 4),
    (5, N'Đã phê duyệt', 'APPROVED', N'Văn bản đã được phê duyệt', 5),
    (6, N'Từ chối', 'REJECTED', N'Văn bản bị từ chối', 6),
    (7, N'Hoàn thành', 'COMPLETED', N'Quy trình hoàn tất', 7);

SET IDENTITY_INSERT DocumentStatuses OFF;

-- =============================================
-- 3. WORKFLOW ACTIONS
-- =============================================
SET IDENTITY_INSERT WorkflowActions ON;

INSERT INTO WorkflowActions (ActionId, ActionName, ActionCode, Description)
VALUES 
    (1, N'Tạo mới', 'CREATE', N'Tạo văn bản mới'),
    (2, N'Gửi duyệt', 'SUBMIT', N'Gửi văn bản lên cấp trên để xem xét'),
    (3, N'Phê duyệt', 'APPROVE', N'Phê duyệt văn bản'),
    (4, N'Từ chối', 'REJECT', N'Từ chối văn bản'),
    (5, N'Yêu cầu chỉnh sửa', 'REQUEST_REVISION', N'Yêu cầu chỉnh sửa và gửi lại'),
    (6, N'Chỉnh sửa', 'EDIT', N'Chỉnh sửa nội dung văn bản'),
    (7, N'Chuyển tiếp', 'FORWARD', N'Chuyển tiếp văn bản đến người khác'),
    (8, N'Hoàn thành', 'COMPLETE', N'Đánh dấu hoàn thành quy trình');

SET IDENTITY_INSERT WorkflowActions OFF;

-- =============================================
-- 4. DOCUMENT CATEGORIES
-- =============================================
SET IDENTITY_INSERT DocumentCategories ON;

INSERT INTO DocumentCategories (CategoryId, CategoryName, CategoryCode, Description)
VALUES 
    (1, N'Văn bản hành chính', 'VB_HC', N'Các văn bản hành chính nội bộ'),
    (2, N'Báo cáo', 'BAO_CAO', N'Các loại báo cáo'),
    (3, N'Công văn', 'CONG_VAN', N'Công văn đi và đến'),
    (4, N'Quyết định', 'QUYET_DINH', N'Quyết định, quy định'),
    (5, N'Hợp đồng', 'HOP_DONG', N'Hợp đồng, thỏa thuận'),
    (6, N'Thông báo', 'THONG_BAO', N'Thông báo nội bộ'),
    (7, N'Đề xuất', 'DE_XUAT', N'Đề xuất, kiến nghị'),
    (8, N'Khác', 'KHAC', N'Các loại văn bản khác');

SET IDENTITY_INSERT DocumentCategories OFF;

-- =============================================
-- 5. NOTIFICATION TYPES
-- =============================================
SET IDENTITY_INSERT NotificationTypes ON;

INSERT INTO NotificationTypes (NotificationTypeId, TypeName, TypeCode, Description)
VALUES 
    (1, N'Văn bản mới được giao', 'DOC_ASSIGNED', N'Có văn bản mới được giao cho bạn'),
    (2, N'Văn bản được phê duyệt', 'DOC_APPROVED', N'Văn bản của bạn đã được phê duyệt'),
    (3, N'Văn bản bị từ chối', 'DOC_REJECTED', N'Văn bản của bạn bị từ chối'),
    (4, N'Yêu cầu chỉnh sửa', 'DOC_REVISION_REQUESTED', N'Văn bản của bạn cần chỉnh sửa'),
    (5, N'Bình luận mới', 'NEW_COMMENT', N'Có bình luận mới trên văn bản của bạn'),
    (6, N'Nhắc nhở hạn chót', 'DEADLINE_REMINDER', N'Nhắc nhở về hạn chót văn bản'),
    (7, N'Văn bản quá hạn', 'DOC_OVERDUE', N'Văn bản đã quá hạn chót');

SET IDENTITY_INSERT NotificationTypes OFF;

-- =============================================
-- 6. DEPARTMENTS
-- =============================================
SET IDENTITY_INSERT Departments ON;

INSERT INTO Departments (DepartmentId, DepartmentName, DepartmentCode, Description)
VALUES 
    (1, N'Phòng Hành chính', 'HANH_CHINH', N'Phòng hành chính - nhân sự'),
    (2, N'Phòng Kế toán', 'KE_TOAN', N'Phòng kế toán - tài chính'),
    (3, N'Phòng Kinh doanh', 'KINH_DOANH', N'Phòng kinh doanh - marketing'),
    (4, N'Phòng Kỹ thuật', 'KY_THUAT', N'Phòng kỹ thuật - công nghệ thông tin');

SET IDENTITY_INSERT Departments OFF;

-- =============================================
-- 7. SAMPLE USERS (Password: Admin@123)
-- =============================================
-- Note: In production, use proper password hashing (BCrypt, PBKDF2, etc.)
-- This is example hash for "Admin@123" using BCrypt

SET IDENTITY_INSERT Users ON;

INSERT INTO Users (UserId, Username, Email, PasswordHash, FullName, RoleId, DepartmentId, IsActive)
VALUES 
    -- Admin
    (1, 'admin', 'admin@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Nguyễn Văn Admin', 4, 1, 1),
    
    -- Phòng Hành chính
    (2, 'truongphong_hc', 'truongphong.hc@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Trần Thị Mai', 3, 1, 1),
    (3, 'phophong_hc', 'phophong.hc@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Lê Văn Hùng', 2, 1, 1),
    (4, 'troly_hc1', 'troly.hc1@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Phạm Thị Lan', 1, 1, 1),
    (5, 'troly_hc2', 'troly.hc2@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Hoàng Văn Nam', 1, 1, 1),
    
    -- Phòng Kế toán
    (6, 'truongphong_kt', 'truongphong.kt@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Đỗ Thị Hương', 3, 2, 1),
    (7, 'phophong_kt', 'phophong.kt@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Vũ Văn Dũng', 2, 2, 1),
    (8, 'troly_kt1', 'troly.kt1@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Ngô Thị Thu', 1, 2, 1),
    
    -- Phòng Kinh doanh
    (9, 'truongphong_kd', 'truongphong.kd@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Bùi Văn Thắng', 3, 3, 1),
    (10, 'phophong_kd', 'phophong.kd@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Đinh Thị Hoa', 2, 3, 1),
    (11, 'troly_kd1', 'troly.kd1@company.com', '$2a$11$7LWZ3wvVc7xFPRBqX9DLqeBbAcNYLmQp8e5aLYKY6xmZXrqWkBfNK', N'Trịnh Văn An', 1, 3, 1);

SET IDENTITY_INSERT Users OFF;

-- Update Department Managers
UPDATE Departments SET ManagerUserId = 2, ViceManagerUserId = 3 WHERE DepartmentId = 1; -- Hành chính
UPDATE Departments SET ManagerUserId = 6, ViceManagerUserId = 7 WHERE DepartmentId = 2; -- Kế toán
UPDATE Departments SET ManagerUserId = 9, ViceManagerUserId = 10 WHERE DepartmentId = 3; -- Kinh doanh

-- =============================================
-- 8. SYSTEM SETTINGS
-- =============================================
INSERT INTO SystemSettings (SettingKey, SettingValue, SettingType, Description, IsEditable)
VALUES 
    ('DOCUMENT_NUMBER_PREFIX', 'DOC', 'String', N'Tiền tố cho mã văn bản', 1),
    ('MAX_FILE_SIZE_MB', '50', 'Integer', N'Kích thước file tối đa (MB)', 1),
    ('ALLOWED_FILE_EXTENSIONS', '.docx,.xlsx,.pptx,.doc,.xls,.ppt', 'String', N'Các định dạng file được phép', 1),
    ('DEFAULT_DOCUMENT_PRIORITY', '2', 'Integer', N'Độ ưu tiên mặc định (1=Cao, 2=Trung bình, 3=Thấp)', 1),
    ('AUTO_ASSIGN_TO_VICE_MANAGER', 'true', 'Boolean', N'Tự động giao cho phó phòng khi trợ lý gửi', 1),
    ('ENABLE_EMAIL_NOTIFICATIONS', 'true', 'Boolean', N'Bật thông báo qua email', 1),
    ('COLLABORA_SERVER_URL', 'http://localhost:9980', 'String', N'URL của Collabora Online server', 1),
    ('FILE_STORAGE_PATH', 'D:/DocumentStorage', 'String', N'Đường dẫn lưu trữ file', 1),
    ('SESSION_TIMEOUT_MINUTES', '30', 'Integer', N'Thời gian timeout của phiên làm việc (phút)', 1),
    ('REQUIRE_COMMENT_ON_REJECT', 'true', 'Boolean', N'Bắt buộc ghi chú khi từ chối văn bản', 1);

GO

-- =============================================
-- 9. SAMPLE DOCUMENT DATA (Optional)
-- =============================================

-- Create a sample document from Assistant
SET IDENTITY_INSERT Documents ON;

INSERT INTO Documents (
    DocumentId, DocumentNumber, Title, Description, CategoryId, StatusId,
    CreatedByUserId, CurrentHandlerUserId, CurrentWorkflowLevel,
    FileName, FileExtension, FilePath, FileSize, 
    DepartmentId, Priority, CreatedAt
)
VALUES 
    (1, 'DOC-20250101-0001', N'Báo cáo tổng kết năm 2024', 
     N'Báo cáo tổng kết hoạt động của phòng hành chính năm 2024', 
     2, 1, 4, 4, 1, 
     'BaoCaoTongKet2024.docx', '.docx', '/documents/2025/01/BaoCaoTongKet2024.docx', 102400,
     1, 2, GETDATE());

SET IDENTITY_INSERT Documents OFF;

-- Create initial version
SET IDENTITY_INSERT DocumentVersions ON;

INSERT INTO DocumentVersions (
    VersionId, DocumentId, VersionNumber, FileName, FilePath, FileSize,
    CreatedByUserId, ChangeDescription, IsCurrentVersion, CreatedAt
)
VALUES 
    (1, 1, 1, 'BaoCaoTongKet2024.docx', '/documents/2025/01/BaoCaoTongKet2024_v1.docx', 102400,
     4, N'Phiên bản khởi tạo', 1, GETDATE());

SET IDENTITY_INSERT DocumentVersions OFF;

-- Create workflow history for document creation
SET IDENTITY_INSERT DocumentWorkflowHistory ON;

INSERT INTO DocumentWorkflowHistory (
    HistoryId, DocumentId, VersionId, ActionId, FromUserId, ToUserId,
    FromWorkflowLevel, ToWorkflowLevel, Comments, PreviousStatusId, NewStatusId
)
VALUES 
    (1, 1, 1, 1, 4, 4, 1, 1, N'Tạo văn bản mới', NULL, 1);

SET IDENTITY_INSERT DocumentWorkflowHistory OFF;

GO

PRINT 'Seed data inserted successfully!';
PRINT '';
PRINT 'Sample Login Credentials (All passwords: Admin@123):';
PRINT '================================================';
PRINT 'Admin:           admin / admin@company.com';
PRINT '';
PRINT 'Phòng Hành chính:';
PRINT '  Trưởng phòng:  truongphong_hc / truongphong.hc@company.com';
PRINT '  Phó phòng:     phophong_hc / phophong.hc@company.com';
PRINT '  Trợ lý 1:      troly_hc1 / troly.hc1@company.com';
PRINT '  Trợ lý 2:      troly_hc2 / troly.hc2@company.com';
PRINT '';
PRINT 'Phòng Kế toán:';
PRINT '  Trưởng phòng:  truongphong_kt / truongphong.kt@company.com';
PRINT '  Phó phòng:     phophong_kt / phophong.kt@company.com';
PRINT '  Trợ lý:        troly_kt1 / troly.kt1@company.com';
PRINT '';
PRINT 'Phòng Kinh doanh:';
PRINT '  Trưởng phòng:  truongphong_kd / truongphong.kd@company.com';
PRINT '  Phó phòng:     phophong_kd / phophong.kd@company.com';
PRINT '  Trợ lý:        troly_kd1 / troly.kd1@company.com';
PRINT '================================================';



----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------




----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------



-- =============================================
-- Stored Procedures for Document Collaboration System
-- =============================================

USE DocumentCollaborationDB;
GO

-- =============================================
-- 1. USER MANAGEMENT
-- =============================================

-- Get User by Username
CREATE OR ALTER PROCEDURE sp_GetUserByUsername
    @Username NVARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT 
        u.UserId, u.Username, u.Email, u.PasswordHash, u.FullName,
        u.RoleId, r.RoleName, r.RoleLevel,
        u.DepartmentId, d.DepartmentName, d.DepartmentCode,
        u.IsActive, u.LastLoginAt, u.CreatedAt, u.UpdatedAt
    FROM Users u
    INNER JOIN Roles r ON u.RoleId = r.RoleId
    LEFT JOIN Departments d ON u.DepartmentId = d.DepartmentId
    WHERE u.Username = @Username AND u.IsActive = 1;
END
GO

-- Update Last Login
CREATE OR ALTER PROCEDURE sp_UpdateLastLogin
    @UserId INT
AS
BEGIN
    SET NOCOUNT ON;
    
    UPDATE Users 
    SET LastLoginAt = GETDATE()
    WHERE UserId = @UserId;
END
GO

-- Get Users by Role and Department
CREATE OR ALTER PROCEDURE sp_GetUsersByRoleAndDepartment
    @RoleLevel INT = NULL,
    @DepartmentId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT 
        u.UserId, u.Username, u.Email, u.FullName,
        u.RoleId, r.RoleName, r.RoleLevel,
        u.DepartmentId, d.DepartmentName,
        u.IsActive
    FROM Users u
    INNER JOIN Roles r ON u.RoleId = r.RoleId
    LEFT JOIN Departments d ON u.DepartmentId = d.DepartmentId
    WHERE 
        (@RoleLevel IS NULL OR r.RoleLevel = @RoleLevel)
        AND (@DepartmentId IS NULL OR u.DepartmentId = @DepartmentId)
        AND u.IsActive = 1
    ORDER BY r.RoleLevel, u.FullName;
END
GO

-- =============================================
-- 2. DOCUMENT MANAGEMENT
-- =============================================

-- Create New Document
CREATE OR ALTER PROCEDURE sp_CreateDocument
    @DocumentNumber NVARCHAR(100),
    @Title NVARCHAR(500),
    @Description NVARCHAR(MAX),
    @CategoryId INT,
    @CreatedByUserId INT,
    @DepartmentId INT,
    @FileName NVARCHAR(255),
    @FileExtension NVARCHAR(10),
    @FilePath NVARCHAR(1000),
    @FileSize BIGINT,
    @Priority INT = 2,
    @DueDate DATETIME2 = NULL,
    @DocumentId INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    
    BEGIN TRY
        -- Get Draft status ID
        DECLARE @DraftStatusId INT;
        SELECT @DraftStatusId = StatusId FROM DocumentStatuses WHERE StatusCode = 'DRAFT';
        
        -- Insert document
        INSERT INTO Documents (
            DocumentNumber, Title, Description, CategoryId, StatusId,
            CreatedByUserId, CurrentHandlerUserId, CurrentWorkflowLevel,
            FileName, FileExtension, FilePath, FileSize,
            DepartmentId, Priority, DueDate, CreatedAt, UpdatedAt
        )
        VALUES (
            @DocumentNumber, @Title, @Description, @CategoryId, @DraftStatusId,
            @CreatedByUserId, @CreatedByUserId, 1,
            @FileName, @FileExtension, @FilePath, @FileSize,
            @DepartmentId, @Priority, @DueDate, GETDATE(), GETDATE()
        );
        
        SET @DocumentId = SCOPE_IDENTITY();
        
        -- Create initial version
        INSERT INTO DocumentVersions (
            DocumentId, VersionNumber, FileName, FilePath, FileSize,
            CreatedByUserId, ChangeDescription, IsCurrentVersion, CreatedAt
        )
        VALUES (
            @DocumentId, 1, @FileName, @FilePath, @FileSize,
            @CreatedByUserId, N'Phiên bản khởi tạo', 1, GETDATE()
        );
        
        DECLARE @VersionId INT = SCOPE_IDENTITY();
        
        -- Log to workflow history
        DECLARE @CreateActionId INT;
        SELECT @CreateActionId = ActionId FROM WorkflowActions WHERE ActionCode = 'CREATE';
        
        INSERT INTO DocumentWorkflowHistory (
            DocumentId, VersionId, ActionId, FromUserId, ToUserId,
            FromWorkflowLevel, ToWorkflowLevel, Comments, NewStatusId, ActionAt
        )
        VALUES (
            @DocumentId, @VersionId, @CreateActionId, @CreatedByUserId, @CreatedByUserId,
            1, 1, N'Tạo văn bản mới', @DraftStatusId, GETDATE()
        );
        
        -- Log to audit trail
        INSERT INTO AuditLogs (UserId, ActionType, EntityType, EntityId, ActionDescription, NewValue, CreatedAt)
        VALUES (
            @CreatedByUserId, 'CREATE', 'Document', @DocumentId,
            N'Tạo văn bản mới: ' + @Title,
            (SELECT * FROM Documents WHERE DocumentId = @DocumentId FOR JSON PATH),
            GETDATE()
        );
        
        COMMIT TRANSACTION;
        
        SELECT @DocumentId AS DocumentId;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        
        THROW;
    END CATCH
END
GO

-- Submit Document to Next Level
CREATE OR ALTER PROCEDURE sp_SubmitDocument
    @DocumentId INT,
    @FromUserId INT,
    @ToUserId INT,
    @Comments NVARCHAR(MAX) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    
    BEGIN TRY
        -- Get current document info
        DECLARE @CurrentLevel INT, @CurrentStatusId INT, @CurrentVersionId INT;
        SELECT 
            @CurrentLevel = CurrentWorkflowLevel,
            @CurrentStatusId = StatusId
        FROM Documents WHERE DocumentId = @DocumentId;
        
        -- Get current version
        SELECT @CurrentVersionId = VersionId 
        FROM DocumentVersions 
        WHERE DocumentId = @DocumentId AND IsCurrentVersion = 1;
        
        -- Determine new status
        DECLARE @NewStatusId INT;
        IF @CurrentLevel = 1 -- Assistant submitting
            SELECT @NewStatusId = StatusId FROM DocumentStatuses WHERE StatusCode = 'PENDING';
        ELSE IF @CurrentLevel = 2 -- Vice Manager submitting
            SELECT @NewStatusId = StatusId FROM DocumentStatuses WHERE StatusCode = 'IN_REVIEW';
        
        -- Get new workflow level based on target user's role
        DECLARE @ToUserRoleLevel INT;
        SELECT @ToUserRoleLevel = r.RoleLevel
        FROM Users u
        INNER JOIN Roles r ON u.RoleId = r.RoleId
        WHERE u.UserId = @ToUserId;
        
        -- Update document
        UPDATE Documents
        SET 
            StatusId = @NewStatusId,
            CurrentHandlerUserId = @ToUserId,
            CurrentWorkflowLevel = @ToUserRoleLevel,
            SubmittedAt = GETDATE(),
            UpdatedAt = GETDATE()
        WHERE DocumentId = @DocumentId;
        
        -- Log to workflow history
        DECLARE @SubmitActionId INT;
        SELECT @SubmitActionId = ActionId FROM WorkflowActions WHERE ActionCode = 'SUBMIT';
        
        INSERT INTO DocumentWorkflowHistory (
            DocumentId, VersionId, ActionId, FromUserId, ToUserId,
            FromWorkflowLevel, ToWorkflowLevel, Comments,
            PreviousStatusId, NewStatusId, ActionAt
        )
        VALUES (
            @DocumentId, @CurrentVersionId, @SubmitActionId, @FromUserId, @ToUserId,
            @CurrentLevel, @ToUserRoleLevel, @Comments,
            @CurrentStatusId, @NewStatusId, GETDATE()
        );
        
        -- Create assignment
        INSERT INTO DocumentAssignments (
            DocumentId, AssignedToUserId, AssignedByUserId, 
            WorkflowLevel, IsActive, AssignedAt
        )
        VALUES (
            @DocumentId, @ToUserId, @FromUserId,
            @ToUserRoleLevel, 1, GETDATE()
        );
        
        -- Create notification
        DECLARE @NotificationTypeId INT;
        SELECT @NotificationTypeId = NotificationTypeId 
        FROM NotificationTypes WHERE TypeCode = 'DOC_ASSIGNED';
        
        DECLARE @DocumentTitle NVARCHAR(500);
        SELECT @DocumentTitle = Title FROM Documents WHERE DocumentId = @DocumentId;
        
        INSERT INTO Notifications (
            UserId, NotificationTypeId, DocumentId,
            Title, Message, Link, CreatedAt
        )
        VALUES (
            @ToUserId, @NotificationTypeId, @DocumentId,
            N'Văn bản mới được giao',
            N'Bạn có văn bản mới cần xem xét: ' + @DocumentTitle,
            '/documents/' + CAST(@DocumentId AS NVARCHAR),
            GETDATE()
        );
        
        -- Audit log
        INSERT INTO AuditLogs (UserId, ActionType, EntityType, EntityId, ActionDescription, CreatedAt)
        VALUES (
            @FromUserId, 'SUBMIT', 'Document', @DocumentId,
            N'Gửi văn bản từ cấp ' + CAST(@CurrentLevel AS NVARCHAR) + 
            N' lên cấp ' + CAST(@ToUserRoleLevel AS NVARCHAR),
            GETDATE()
        );
        
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        
        THROW;
    END CATCH
END
GO

-- Approve Document
CREATE OR ALTER PROCEDURE sp_ApproveDocument
    @DocumentId INT,
    @ApprovedByUserId INT,
    @Comments NVARCHAR(MAX) = NULL,
    @SendToNextLevel BIT = 0, -- If true, send to manager; if false, complete
    @NextLevelUserId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    
    BEGIN TRY
        DECLARE @CurrentStatusId INT, @CurrentLevel INT, @CurrentVersionId INT;
        SELECT 
            @CurrentStatusId = StatusId,
            @CurrentLevel = CurrentWorkflowLevel
        FROM Documents WHERE DocumentId = @DocumentId;
        
        SELECT @CurrentVersionId = VersionId 
        FROM DocumentVersions 
        WHERE DocumentId = @DocumentId AND IsCurrentVersion = 1;
        
        DECLARE @ApproveActionId INT, @NewStatusId INT;
        SELECT @ApproveActionId = ActionId FROM WorkflowActions WHERE ActionCode = 'APPROVE';
        
        IF @SendToNextLevel = 1 AND @NextLevelUserId IS NOT NULL
        BEGIN
            -- Send to next level (e.g., Vice Manager -> Manager)
            SELECT @NewStatusId = StatusId FROM DocumentStatuses WHERE StatusCode = 'IN_REVIEW';
            
            DECLARE @NextUserRoleLevel INT;
            SELECT @NextUserRoleLevel = r.RoleLevel
            FROM Users u
            INNER JOIN Roles r ON u.RoleId = r.RoleId
            WHERE u.UserId = @NextLevelUserId;
            
            UPDATE Documents
            SET 
                StatusId = @NewStatusId,
                CurrentHandlerUserId = @NextLevelUserId,
                CurrentWorkflowLevel = @NextUserRoleLevel,
                UpdatedAt = GETDATE()
            WHERE DocumentId = @DocumentId;
            
            -- Create assignment
            INSERT INTO DocumentAssignments (
                DocumentId, AssignedToUserId, AssignedByUserId,
                WorkflowLevel, IsActive, AssignedAt
            )
            VALUES (
                @DocumentId, @NextLevelUserId, @ApprovedByUserId,
                @NextUserRoleLevel, 1, GETDATE()
            );
            
            -- Notification
            DECLARE @NotificationTypeId INT;
            SELECT @NotificationTypeId = NotificationTypeId 
            FROM NotificationTypes WHERE TypeCode = 'DOC_ASSIGNED';
            
            DECLARE @DocumentTitle NVARCHAR(500);
            SELECT @DocumentTitle = Title FROM Documents WHERE DocumentId = @DocumentId;
            
            INSERT INTO Notifications (
                UserId, NotificationTypeId, DocumentId,
                Title, Message, Link, CreatedAt
            )
            VALUES (
                @NextLevelUserId, @NotificationTypeId, @DocumentId,
                N'Văn bản mới được giao',
                N'Bạn có văn bản cần phê duyệt: ' + @DocumentTitle,
                '/documents/' + CAST(@DocumentId AS NVARCHAR),
                GETDATE()
            );
        END
        ELSE
        BEGIN
            -- Final approval - complete the document
            SELECT @NewStatusId = StatusId FROM DocumentStatuses WHERE StatusCode = 'APPROVED';
            
            UPDATE Documents
            SET 
                StatusId = @NewStatusId,
                ApprovedAt = GETDATE(),
                CompletedAt = GETDATE(),
                UpdatedAt = GETDATE()
            WHERE DocumentId = @DocumentId;
            
            -- Notify document creator
            DECLARE @CreatorUserId INT;
            SELECT @CreatorUserId = CreatedByUserId FROM Documents WHERE DocumentId = @DocumentId;
            
            SET @NotificationTypeId = NULL;
            SELECT @NotificationTypeId = NotificationTypeId 
            FROM NotificationTypes WHERE TypeCode = 'DOC_APPROVED';
            
            SET @DocumentTitle = NULL;
            SELECT @DocumentTitle = Title FROM Documents WHERE DocumentId = @DocumentId;
            
            INSERT INTO Notifications (
                UserId, NotificationTypeId, DocumentId,
                Title, Message, Link, CreatedAt
            )
            VALUES (
                @CreatorUserId, @NotificationTypeId, @DocumentId,
                N'Văn bản đã được phê duyệt',
                N'Văn bản của bạn đã được phê duyệt: ' + @DocumentTitle,
                '/documents/' + CAST(@DocumentId AS NVARCHAR),
                GETDATE()
            );
        END
        
        -- Log to workflow history
        INSERT INTO DocumentWorkflowHistory (
            DocumentId, VersionId, ActionId, FromUserId, ToUserId,
            FromWorkflowLevel, ToWorkflowLevel, Comments,
            PreviousStatusId, NewStatusId, ActionAt
        )
        VALUES (
            @DocumentId, @CurrentVersionId, @ApproveActionId, 
            @ApprovedByUserId, @NextLevelUserId,
            @CurrentLevel, 
            CASE WHEN @SendToNextLevel = 1 THEN @NextUserRoleLevel ELSE NULL END,
            @Comments, @CurrentStatusId, @NewStatusId, GETDATE()
        );
        
        -- Deactivate current assignment
        UPDATE DocumentAssignments
        SET IsActive = 0, CompletedAt = GETDATE()
        WHERE DocumentId = @DocumentId AND IsActive = 1;
        
        -- Audit log
        INSERT INTO AuditLogs (UserId, ActionType, EntityType, EntityId, ActionDescription, CreatedAt)
        VALUES (
            @ApprovedByUserId, 'APPROVE', 'Document', @DocumentId,
            N'Phê duyệt văn bản' + CASE WHEN @SendToNextLevel = 1 THEN N' và chuyển tiếp' ELSE N' (hoàn thành)' END,
            GETDATE()
        );
        
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        
        THROW;
    END CATCH
END
GO

-- Request Revision
CREATE OR ALTER PROCEDURE sp_RequestRevision
    @DocumentId INT,
    @RequestedByUserId INT,
    @SendBackToUserId INT,
    @Comments NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    
    BEGIN TRY
        DECLARE @CurrentStatusId INT, @CurrentLevel INT, @CurrentVersionId INT;
        SELECT 
            @CurrentStatusId = StatusId,
            @CurrentLevel = CurrentWorkflowLevel
        FROM Documents WHERE DocumentId = @DocumentId;
        
        SELECT @CurrentVersionId = VersionId 
        FROM DocumentVersions 
        WHERE DocumentId = @DocumentId AND IsCurrentVersion = 1;
        
        -- Get revision status
        DECLARE @RevisionStatusId INT;
        SELECT @RevisionStatusId = StatusId 
        FROM DocumentStatuses WHERE StatusCode = 'REVISION_REQUESTED';
        
        -- Get target user role level
        DECLARE @TargetUserRoleLevel INT;
        SELECT @TargetUserRoleLevel = r.RoleLevel
        FROM Users u
        INNER JOIN Roles r ON u.RoleId = r.RoleId
        WHERE u.UserId = @SendBackToUserId;
        
        -- Update document
        UPDATE Documents
        SET 
            StatusId = @RevisionStatusId,
            CurrentHandlerUserId = @SendBackToUserId,
            CurrentWorkflowLevel = @TargetUserRoleLevel,
            UpdatedAt = GETDATE()
        WHERE DocumentId = @DocumentId;
        
        -- Log to workflow history
        DECLARE @RevisionActionId INT;
        SELECT @RevisionActionId = ActionId 
        FROM WorkflowActions WHERE ActionCode = 'REQUEST_REVISION';
        
        INSERT INTO DocumentWorkflowHistory (
            DocumentId, VersionId, ActionId, FromUserId, ToUserId,
            FromWorkflowLevel, ToWorkflowLevel, Comments,
            PreviousStatusId, NewStatusId, ActionAt
        )
        VALUES (
            @DocumentId, @CurrentVersionId, @RevisionActionId,
            @RequestedByUserId, @SendBackToUserId,
            @CurrentLevel, @TargetUserRoleLevel, @Comments,
            @CurrentStatusId, @RevisionStatusId, GETDATE()
        );
        
        -- Create assignment
        INSERT INTO DocumentAssignments (
            DocumentId, AssignedToUserId, AssignedByUserId,
            WorkflowLevel, IsActive, AssignedAt
        )
        VALUES (
            @DocumentId, @SendBackToUserId, @RequestedByUserId,
            @TargetUserRoleLevel, 1, GETDATE()
        );
        
        -- Deactivate previous assignment
        UPDATE DocumentAssignments
        SET IsActive = 0, CompletedAt = GETDATE()
        WHERE DocumentId = @DocumentId 
            AND AssignedToUserId = @RequestedByUserId
            AND IsActive = 1;
        
        -- Create notification
        DECLARE @NotificationTypeId INT;
        SELECT @NotificationTypeId = NotificationTypeId 
        FROM NotificationTypes WHERE TypeCode = 'DOC_REVISION_REQUESTED';
        
        DECLARE @DocumentTitle NVARCHAR(500);
        SELECT @DocumentTitle = Title FROM Documents WHERE DocumentId = @DocumentId;
        
        INSERT INTO Notifications (
            UserId, NotificationTypeId, DocumentId,
            Title, Message, Link, CreatedAt
        )
        VALUES (
            @SendBackToUserId, @NotificationTypeId, @DocumentId,
            N'Yêu cầu chỉnh sửa văn bản',
            N'Văn bản cần chỉnh sửa: ' + @DocumentTitle + N'. Ghi chú: ' + @Comments,
            '/documents/' + CAST(@DocumentId AS NVARCHAR),
            GETDATE()
        );
        
        -- Audit log
        INSERT INTO AuditLogs (UserId, ActionType, EntityType, EntityId, ActionDescription, CreatedAt)
        VALUES (
            @RequestedByUserId, 'REQUEST_REVISION', 'Document', @DocumentId,
            N'Yêu cầu chỉnh sửa văn bản',
            GETDATE()
        );
        
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        
        THROW;
    END CATCH
END
GO

-- Reject Document
CREATE OR ALTER PROCEDURE sp_RejectDocument
    @DocumentId INT,
    @RejectedByUserId INT,
    @Comments NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    
    BEGIN TRY
        DECLARE @CurrentStatusId INT, @CurrentLevel INT, @CurrentVersionId INT;
        SELECT 
            @CurrentStatusId = StatusId,
            @CurrentLevel = CurrentWorkflowLevel
        FROM Documents WHERE DocumentId = @DocumentId;
        
        SELECT @CurrentVersionId = VersionId 
        FROM DocumentVersions 
        WHERE DocumentId = @DocumentId AND IsCurrentVersion = 1;
        
        -- Get rejected status
        DECLARE @RejectedStatusId INT;
        SELECT @RejectedStatusId = StatusId 
        FROM DocumentStatuses WHERE StatusCode = 'REJECTED';
        
        -- Update document
        UPDATE Documents
        SET 
            StatusId = @RejectedStatusId,
            RejectedAt = GETDATE(),
            CompletedAt = GETDATE(),
            UpdatedAt = GETDATE()
        WHERE DocumentId = @DocumentId;
        
        -- Log to workflow history
        DECLARE @RejectActionId INT;
        SELECT @RejectActionId = ActionId FROM WorkflowActions WHERE ActionCode = 'REJECT';
        
        INSERT INTO DocumentWorkflowHistory (
            DocumentId, VersionId, ActionId, FromUserId,
            FromWorkflowLevel, Comments,
            PreviousStatusId, NewStatusId, ActionAt
        )
        VALUES (
            @DocumentId, @CurrentVersionId, @RejectActionId,
            @RejectedByUserId,
            @CurrentLevel, @Comments,
            @CurrentStatusId, @RejectedStatusId, GETDATE()
        );
        
        -- Deactivate assignment
        UPDATE DocumentAssignments
        SET IsActive = 0, CompletedAt = GETDATE()
        WHERE DocumentId = @DocumentId AND IsActive = 1;
        
        -- Notify document creator
        DECLARE @CreatorUserId INT;
        SELECT @CreatorUserId = CreatedByUserId FROM Documents WHERE DocumentId = @DocumentId;
        
        DECLARE @NotificationTypeId INT;
        SELECT @NotificationTypeId = NotificationTypeId 
        FROM NotificationTypes WHERE TypeCode = 'DOC_REJECTED';
        
        DECLARE @DocumentTitle NVARCHAR(500);
        SELECT @DocumentTitle = Title FROM Documents WHERE DocumentId = @DocumentId;
        
        INSERT INTO Notifications (
            UserId, NotificationTypeId, DocumentId,
            Title, Message, Link, CreatedAt
        )
        VALUES (
            @CreatorUserId, @NotificationTypeId, @DocumentId,
            N'Văn bản bị từ chối',
            N'Văn bản của bạn bị từ chối: ' + @DocumentTitle + N'. Lý do: ' + @Comments,
            '/documents/' + CAST(@DocumentId AS NVARCHAR),
            GETDATE()
        );
        
        -- Audit log
        INSERT INTO AuditLogs (UserId, ActionType, EntityType, EntityId, ActionDescription, CreatedAt)
        VALUES (
            @RejectedByUserId, 'REJECT', 'Document', @DocumentId,
            N'Từ chối văn bản: ' + @Comments,
            GETDATE()
        );
        
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        
        THROW;
    END CATCH
END
GO

-- Create New Document Version
CREATE OR ALTER PROCEDURE sp_CreateDocumentVersion
    @DocumentId INT,
    @FileName NVARCHAR(255),
    @FilePath NVARCHAR(1000),
    @FileSize BIGINT,
    @CreatedByUserId INT,
    @ChangeDescription NVARCHAR(MAX),
    @VersionId INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRANSACTION;
    
    BEGIN TRY
        -- Get next version number
        DECLARE @NextVersionNumber INT;
        SELECT @NextVersionNumber = ISNULL(MAX(VersionNumber), 0) + 1
        FROM DocumentVersions
        WHERE DocumentId = @DocumentId;
        
        -- Mark all previous versions as not current
        UPDATE DocumentVersions
        SET IsCurrentVersion = 0
        WHERE DocumentId = @DocumentId AND IsCurrentVersion = 1;
        
        -- Create new version
        INSERT INTO DocumentVersions (
            DocumentId, VersionNumber, FileName, FilePath, FileSize,
            CreatedByUserId, ChangeDescription, IsCurrentVersion, CreatedAt
        )
        VALUES (
            @DocumentId, @NextVersionNumber, @FileName, @FilePath, @FileSize,
            @CreatedByUserId, @ChangeDescription, 1, GETDATE()
        );
        
        SET @VersionId = SCOPE_IDENTITY();
        
        -- Update document file info
        UPDATE Documents
        SET 
            FileName = @FileName,
            FilePath = @FilePath,
            FileSize = @FileSize,
            UpdatedAt = GETDATE()
        WHERE DocumentId = @DocumentId;
        
        -- Log to workflow history
        DECLARE @EditActionId INT;
        SELECT @EditActionId = ActionId FROM WorkflowActions WHERE ActionCode = 'EDIT';
        
        DECLARE @CurrentStatusId INT;
        SELECT @CurrentStatusId = StatusId FROM Documents WHERE DocumentId = @DocumentId;
        
        INSERT INTO DocumentWorkflowHistory (
            DocumentId, VersionId, ActionId, FromUserId, ToUserId,
            FromWorkflowLevel, ToWorkflowLevel, Comments, NewStatusId, ActionAt
        )
        VALUES (
            @DocumentId, @VersionId, @EditActionId, @CreatedByUserId, @CreatedByUserId,
            (SELECT r.RoleLevel FROM Users u INNER JOIN Roles r ON u.RoleId = r.RoleId WHERE u.UserId = @CreatedByUserId),
            (SELECT r.RoleLevel FROM Users u INNER JOIN Roles r ON u.RoleId = r.RoleId WHERE u.UserId = @CreatedByUserId),
            @ChangeDescription, @CurrentStatusId, GETDATE()
        );
        
        -- Audit log
        INSERT INTO AuditLogs (UserId, ActionType, EntityType, EntityId, ActionDescription, CreatedAt)
        VALUES (
            @CreatedByUserId, 'VERSION_CREATE', 'Document', @DocumentId,
            N'Tạo phiên bản mới (v' + CAST(@NextVersionNumber AS NVARCHAR) + N'): ' + @ChangeDescription,
            GETDATE()
        );
        
        COMMIT TRANSACTION;
        
        SELECT @VersionId AS VersionId, @NextVersionNumber AS VersionNumber;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;
        
        THROW;
    END CATCH
END
GO

-- =============================================
-- 3. QUERY PROCEDURES
-- =============================================

-- Get Documents by User (Based on role and workflow level)
CREATE OR ALTER PROCEDURE sp_GetDocumentsByUser
    @UserId INT,
    @StatusFilter NVARCHAR(50) = NULL, -- 'DRAFT', 'PENDING', 'APPROVED', etc.
    @PageNumber INT = 1,
    @PageSize INT = 20
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @RoleLevel INT, @DepartmentId INT;
    SELECT @RoleLevel = r.RoleLevel, @DepartmentId = u.DepartmentId
    FROM Users u
    INNER JOIN Roles r ON u.RoleId = r.RoleId
    WHERE u.UserId = @UserId;
    
    SELECT 
        d.DocumentId, d.DocumentNumber, d.Title, d.Description,
        d.CategoryId, cat.CategoryName,
        d.StatusId, st.StatusName, st.StatusCode,
        d.CreatedByUserId, creator.FullName AS CreatedByName,
        d.CurrentHandlerUserId, handler.FullName AS CurrentHandlerName,
        d.CurrentWorkflowLevel, d.Priority,
        d.FileName, d.FileExtension, d.FileSize,
        d.DueDate, d.SubmittedAt, d.ApprovedAt, d.RejectedAt,
        d.CreatedAt, d.UpdatedAt,
        -- Assignment info
        da.AssignmentId, da.AssignedAt, da.DueDate AS AssignmentDueDate,
        -- Version info
        dv.VersionNumber AS CurrentVersion
    FROM Documents d
    INNER JOIN DocumentCategories cat ON d.CategoryId = cat.CategoryId
    INNER JOIN DocumentStatuses st ON d.StatusId = st.StatusId
    INNER JOIN Users creator ON d.CreatedByUserId = creator.UserId
    LEFT JOIN Users handler ON d.CurrentHandlerUserId = handler.UserId
    LEFT JOIN DocumentAssignments da ON d.DocumentId = da.DocumentId AND da.IsActive = 1
    LEFT JOIN DocumentVersions dv ON d.DocumentId = dv.DocumentId AND dv.IsCurrentVersion = 1
    WHERE 
        d.DepartmentId = @DepartmentId
        AND (
            -- User's own documents
            d.CreatedByUserId = @UserId
            -- OR documents assigned to user
            OR d.CurrentHandlerUserId = @UserId
            -- OR documents at user's level or below (managers can see all)
            OR (@RoleLevel = 3 AND d.CurrentWorkflowLevel <= 3)
        )
        AND (@StatusFilter IS NULL OR st.StatusCode = @StatusFilter)
    ORDER BY 
        CASE WHEN d.CurrentHandlerUserId = @UserId THEN 0 ELSE 1 END,
        d.Priority,
        d.CreatedAt DESC
    OFFSET (@PageNumber - 1) * @PageSize ROWS
    FETCH NEXT @PageSize ROWS ONLY;
    
    -- Get total count
    SELECT COUNT(*) AS TotalCount
    FROM Documents d
    INNER JOIN DocumentStatuses st ON d.StatusId = st.StatusId
    WHERE 
        d.DepartmentId = @DepartmentId
        AND (
            d.CreatedByUserId = @UserId
            OR d.CurrentHandlerUserId = @UserId
            OR (@RoleLevel = 3 AND d.CurrentWorkflowLevel <= 3)
        )
        AND (@StatusFilter IS NULL OR st.StatusCode = @StatusFilter);
END
GO

-- Get Document Details with Full History
CREATE OR ALTER PROCEDURE sp_GetDocumentDetails
    @DocumentId INT
AS
BEGIN
    SET NOCOUNT ON;
    
    -- Document info
    SELECT 
        d.DocumentId, d.DocumentNumber, d.Title, d.Description,
        d.CategoryId, cat.CategoryName, cat.CategoryCode,
        d.StatusId, st.StatusName, st.StatusCode,
        d.CreatedByUserId, creator.FullName AS CreatedByName, creator.Email AS CreatedByEmail,
        d.CurrentHandlerUserId, handler.FullName AS CurrentHandlerName,
        d.CurrentWorkflowLevel, d.Priority,
        d.FileName, d.FileExtension, d.FilePath, d.FileSize,
        d.DepartmentId, dept.DepartmentName,
        d.DueDate, d.SubmittedAt, d.ApprovedAt, d.RejectedAt, d.CompletedAt,
        d.CreatedAt, d.UpdatedAt
    FROM Documents d
    INNER JOIN DocumentCategories cat ON d.CategoryId = cat.CategoryId
    INNER JOIN DocumentStatuses st ON d.StatusId = st.StatusId
    INNER JOIN Users creator ON d.CreatedByUserId = creator.UserId
    LEFT JOIN Users handler ON d.CurrentHandlerUserId = handler.UserId
    INNER JOIN Departments dept ON d.DepartmentId = dept.DepartmentId
    WHERE d.DocumentId = @DocumentId;
    
    -- Versions
    SELECT 
        dv.VersionId, dv.VersionNumber, dv.FileName, dv.FilePath, dv.FileSize,
        dv.CreatedByUserId, u.FullName AS CreatedByName,
        dv.ChangeDescription, dv.IsCurrentVersion, dv.CreatedAt
    FROM DocumentVersions dv
    INNER JOIN Users u ON dv.CreatedByUserId = u.UserId
    WHERE dv.DocumentId = @DocumentId
    ORDER BY dv.VersionNumber DESC;
    
    -- Workflow history
    SELECT 
        dwh.HistoryId, dwh.ActionId, wa.ActionName, wa.ActionCode,
        dwh.FromUserId, fromUser.FullName AS FromUserName,
        dwh.ToUserId, toUser.FullName AS ToUserName,
        dwh.FromWorkflowLevel, dwh.ToWorkflowLevel,
        dwh.Comments,
        dwh.PreviousStatusId, prevStatus.StatusName AS PreviousStatusName,
        dwh.NewStatusId, newStatus.StatusName AS NewStatusName,
        dwh.ActionAt
    FROM DocumentWorkflowHistory dwh
    INNER JOIN WorkflowActions wa ON dwh.ActionId = wa.ActionId
    INNER JOIN Users fromUser ON dwh.FromUserId = fromUser.UserId
    LEFT JOIN Users toUser ON dwh.ToUserId = toUser.UserId
    LEFT JOIN DocumentStatuses prevStatus ON dwh.PreviousStatusId = prevStatus.StatusId
    INNER JOIN DocumentStatuses newStatus ON dwh.NewStatusId = newStatus.StatusId
    WHERE dwh.DocumentId = @DocumentId
    ORDER BY dwh.ActionAt DESC;
    
    -- Comments
    SELECT 
        dc.CommentId, dc.CommentText, dc.ParentCommentId,
        dc.UserId, u.FullName AS UserName,
        dc.IsResolved, dc.ResolvedByUserId, resolver.FullName AS ResolvedByName,
        dc.ResolvedAt, dc.CreatedAt, dc.UpdatedAt
    FROM DocumentComments dc
    INNER JOIN Users u ON dc.UserId = u.UserId
    LEFT JOIN Users resolver ON dc.ResolvedByUserId = resolver.UserId
    WHERE dc.DocumentId = @DocumentId
    ORDER BY dc.CreatedAt DESC;
END
GO

-- Get User's Notifications
CREATE OR ALTER PROCEDURE sp_GetUserNotifications
    @UserId INT,
    @IsReadFilter BIT = NULL,
    @PageNumber INT = 1,
    @PageSize INT = 20
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT 
        n.NotificationId, n.NotificationTypeId, nt.TypeName,
        n.DocumentId, n.CommentId,
        n.Title, n.Message, n.Link,
        n.IsRead, n.ReadAt, n.CreatedAt
    FROM Notifications n
    INNER JOIN NotificationTypes nt ON n.NotificationTypeId = nt.NotificationTypeId
    WHERE 
        n.UserId = @UserId
        AND (@IsReadFilter IS NULL OR n.IsRead = @IsReadFilter)
    ORDER BY n.CreatedAt DESC
    OFFSET (@PageNumber - 1) * @PageSize ROWS
    FETCH NEXT @PageSize ROWS ONLY;
    
    -- Unread count
    SELECT COUNT(*) AS UnreadCount
    FROM Notifications
    WHERE UserId = @UserId AND IsRead = 0;
END
GO

-- Mark Notification as Read
CREATE OR ALTER PROCEDURE sp_MarkNotificationAsRead
    @NotificationId INT
AS
BEGIN
    SET NOCOUNT ON;
    
    UPDATE Notifications
    SET IsRead = 1, ReadAt = GETDATE()
    WHERE NotificationId = @NotificationId;
END
GO

-- Get Dashboard Statistics
CREATE OR ALTER PROCEDURE sp_GetDashboardStats
    @UserId INT
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @RoleLevel INT, @DepartmentId INT;
    SELECT @RoleLevel = r.RoleLevel, @DepartmentId = u.DepartmentId
    FROM Users u
    INNER JOIN Roles r ON u.RoleId = r.RoleId
    WHERE u.UserId = @UserId;
    
    -- Documents by status
    SELECT 
        st.StatusName, st.StatusCode,
        COUNT(*) AS Count
    FROM Documents d
    INNER JOIN DocumentStatuses st ON d.StatusId = st.StatusId
    WHERE 
        d.DepartmentId = @DepartmentId
        AND (
            d.CreatedByUserId = @UserId
            OR d.CurrentHandlerUserId = @UserId
            OR (@RoleLevel = 3)
        )
    GROUP BY st.StatusName, st.StatusCode, st.DisplayOrder
    ORDER BY st.DisplayOrder;
    
    -- Pending assignments
    SELECT COUNT(*) AS PendingAssignments
    FROM DocumentAssignments
    WHERE AssignedToUserId = @UserId AND IsActive = 1;
    
    -- Documents created this month
    SELECT COUNT(*) AS DocumentsCreatedThisMonth
    FROM Documents
    WHERE 
        CreatedByUserId = @UserId
        AND YEAR(CreatedAt) = YEAR(GETDATE())
        AND MONTH(CreatedAt) = MONTH(GETDATE());
    
    -- Overdue documents
    SELECT COUNT(*) AS OverdueDocuments
    FROM Documents d
    INNER JOIN DocumentAssignments da ON d.DocumentId = da.DocumentId
    WHERE 
        da.AssignedToUserId = @UserId
        AND da.IsActive = 1
        AND da.DueDate < GETDATE()
        AND d.StatusId NOT IN (SELECT StatusId FROM DocumentStatuses WHERE StatusCode IN ('APPROVED', 'REJECTED', 'COMPLETED'));
END
GO

PRINT 'Stored procedures created successfully!';



-- Add ProfilePicture column if it doesn't exist
IF NOT EXISTS (
    SELECT * FROM sys.columns
    WHERE object_id = OBJECT_ID(N'[dbo].[Users]')
    AND name = 'ProfilePicture'
)
BEGIN
    ALTER TABLE [dbo].[Users]
    ADD ProfilePicture NVARCHAR(500) NULL;

    PRINT 'ProfilePicture column added successfully';
END
ELSE
BEGIN
    PRINT 'ProfilePicture column already exists';
END
GO