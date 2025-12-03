-- Migration: Add ProfilePicture column to Users table
-- Date: 2025-12-03

USE DocumentCollaborationDB;
GO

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
