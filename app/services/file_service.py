import os
import shutil
from typing import BinaryIO
from pathlib import Path
from datetime import datetime
from fastapi import UploadFile, HTTPException, status
from app.config import settings
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

class FileService:
    @staticmethod
    def get_base_storage_path() -> Path:
        """
        Lấy đường dẫn gốc của thư mục storage.
        Tự động chuyển đổi từ relative path sang absolute path.
        Hoạt động trên cả Windows và macOS.
        """
        storage_path = Path(settings.FILE_STORAGE_PATH)

        # Nếu là đường dẫn tương đối, chuyển thành absolute path
        # dựa trên thư mục gốc của project (nơi chứa folder app/)
        if not storage_path.is_absolute():
            # Lấy thư mục gốc của project (parent của folder app/)
            project_root = Path(__file__).parent.parent.parent
            storage_path = project_root / storage_path

        # Tạo thư mục nếu chưa tồn tại
        storage_path.mkdir(parents=True, exist_ok=True)

        return storage_path

    @staticmethod
    def get_upload_path(department_id: int, document_number: str) -> str:
        """Generate upload path for document"""
        year = datetime.now().year
        month = datetime.now().strftime("%m")

        # Sử dụng base storage path
        base_path = FileService.get_base_storage_path()
        path = base_path / str(year) / month / str(department_id)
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
        """
        Lưu file và trả về relative path (để lưu vào DB), filename, size.
        Relative path giúp ứng dụng hoạt động trên mọi máy và hệ điều hành.
        """
        filename, file_ext = FileService.validate_file(file)

        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{document_number}_{timestamp}{file_ext}"

        # Get upload directory (absolute path)
        upload_dir = FileService.get_upload_path(department_id, document_number)
        absolute_file_path = Path(upload_dir) / safe_filename

        # Save file
        try:
            with open(absolute_file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
                file_size = len(content)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file: {str(e)}"
            )

        # Tính relative path từ base storage path
        # Ví dụ: "/path/to/storage/2025/12/1/file.docx" -> "2025/12/1/file.docx"
        base_storage = FileService.get_base_storage_path()
        try:
            relative_path = absolute_file_path.relative_to(base_storage)
            # Chuyển thành string với forward slash (hoạt động trên cả Windows và macOS)
            relative_path_str = str(relative_path).replace('\\', '/')
        except ValueError:
            # Nếu không thể tính relative path, trả về absolute path
            relative_path_str = str(absolute_file_path)

        return relative_path_str, safe_filename, file_size

    @staticmethod
    def create_blank_word_document(
        department_id: int,
        document_number: str,
        title: str = "Văn bản mới"
    ) -> tuple[str, str, int]:
        """
        Tạo file Word mới trống với tiêu đề.
        Trả về (relative_path, filename, file_size)
        """
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{document_number}_{timestamp}.docx"

        # Get upload directory (absolute path)
        upload_dir = FileService.get_upload_path(department_id, document_number)
        absolute_file_path = Path(upload_dir) / safe_filename

        try:
            # Create blank document using python-docx
            doc = Document()

            # Add title
            heading = doc.add_heading(title, level=1)
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Add a blank paragraph
            doc.add_paragraph()

            # Save document
            doc.save(str(absolute_file_path))

            # Get file size
            file_size = os.path.getsize(absolute_file_path)

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create Word document: {str(e)}"
            )

        # Calculate relative path from base storage path
        base_storage = FileService.get_base_storage_path()
        try:
            relative_path = absolute_file_path.relative_to(base_storage)
            relative_path_str = str(relative_path).replace('\\', '/')
        except ValueError:
            relative_path_str = str(absolute_file_path)

        return relative_path_str, safe_filename, file_size

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """
        Xóa file từ storage.
        Tự động xử lý cả relative và absolute path.
        """
        try:
            # Sử dụng get_file_path để chuyển thành absolute path
            try:
                absolute_path = FileService.get_file_path(file_path)
            except HTTPException:
                # File không tồn tại
                return False

            if os.path.exists(absolute_path):
                os.remove(absolute_path)
                return True
        except Exception as e:
            print(f"Error deleting file: {str(e)}")

        return False
    
    @staticmethod
    def get_file_path(file_path: str) -> str:
        """
        Lấy đường dẫn tuyệt đối của file.
        Xử lý cả đường dẫn tương đối và tuyệt đối.
        """
        path = Path(file_path)

        # Nếu đã là absolute path, sử dụng trực tiếp
        if path.is_absolute():
            # Kiểm tra nếu file tồn tại
            if path.exists():
                return str(path)
            # Nếu không tồn tại, có thể là path cũ từ Windows
            # Thử chuyển thành relative path và tìm trong storage
            # Ví dụ: "D:/DocumentStorage/2025/12/1/file.docx" -> "2025/12/1/file.docx"
            parts = path.parts
            if 'DocumentStorage' in parts:
                idx = parts.index('DocumentStorage')
                relative_parts = parts[idx + 1:]
                if relative_parts:
                    path = FileService.get_base_storage_path() / Path(*relative_parts)

        # Nếu là relative path, join với base storage path
        else:
            path = FileService.get_base_storage_path() / path

        # Kiểm tra file có tồn tại không
        if not path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"File not found: {file_path}"
            )

        return str(path)