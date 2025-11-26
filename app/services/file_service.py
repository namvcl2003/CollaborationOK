import os
import shutil
from typing import BinaryIO
from pathlib import Path
from datetime import datetime
from fastapi import UploadFile, HTTPException, status
from app.config import settings

class FileService:
    @staticmethod
    def get_upload_path(department_id: int, document_number: str) -> str:
        """Generate upload path for document"""
        year = datetime.now().year
        month = datetime.now().strftime("%m")
        
        path = Path(settings.FILE_STORAGE_PATH) / str(year) / month / str(department_id)
        path.mkdir(parents=True, exist_ok=True)
        
        return str(path)
    
    @staticmethod
    def validate_file(file: UploadFile) -> tuple[str, str]:
        """Validate uploaded file"""
        # Check file extension
        file_ext = Path(file.filename).suffix.lower()
        allowed_extensions = settings.ALLOWED_FILE_EXTENSIONS.split(",")
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type not allowed. Allowed types: {settings.ALLOWED_FILE_EXTENSIONS}"
            )
        
        # Check file size (if we can get it)
        if hasattr(file, 'size') and file.size:
            max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
            if file.size > max_size:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB"
                )
        
        return file.filename, file_ext
    
    @staticmethod
    async def save_file(
        file: UploadFile,
        department_id: int,
        document_number: str
    ) -> tuple[str, str, int]:
        """Save uploaded file and return path, filename, size"""
        filename, file_ext = FileService.validate_file(file)
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{document_number}_{timestamp}{file_ext}"
        
        # Get upload directory
        upload_dir = FileService.get_upload_path(department_id, document_number)
        file_path = os.path.join(upload_dir, safe_filename)
        
        # Save file
        try:
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
                file_size = len(content)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file: {str(e)}"
            )
        
        return file_path, safe_filename, file_size
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Delete file from storage"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
        except Exception as e:
            print(f"Error deleting file: {str(e)}")
        
        return False
    
    @staticmethod
    def get_file_path(file_path: str) -> str:
        """Get absolute file path"""
        if not os.path.isabs(file_path):
            file_path = os.path.join(settings.FILE_STORAGE_PATH, file_path)
        
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found"
            )
        
        return file_path