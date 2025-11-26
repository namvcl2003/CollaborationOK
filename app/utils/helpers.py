from datetime import datetime
from typing import Optional
import re

def validate_vietnamese_text(text: str) -> bool:
    """Validate Vietnamese text"""
    # Allow Vietnamese characters
    vietnamese_pattern = re.compile(r'^[a-zA-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠàáâãèéêìíòóôõùúăđĩũơƯĂẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼỀỀỂưăạảấầẩẫậắằẳẵặẹẻẽềềểỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪễệỉịọỏốồổỗộớờởỡợụủứừỬỮỰỲỴÝỶỸửữựỳỵỷỹ\s\d\W]+$')
    return bool(vietnamese_pattern.match(text))

def format_file_size(size_bytes: int) -> str:
    """Format file size to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

def generate_document_preview(file_path: str, max_length: int = 500) -> Optional[str]:
    """Generate text preview from document (for search/indexing)"""
    # This would integrate with document parsing libraries
    # like python-docx for .docx files
    pass

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal"""
    # Remove any path components
    filename = filename.split('/')[-1].split('\\')[-1]
    # Remove any non-alphanumeric characters except dots and dashes
    filename = re.sub(r'[^\w\s.-]', '', filename)
    return filename

def calculate_workflow_duration(start_time: datetime, end_time: datetime) -> dict:
    """Calculate duration in days, hours, minutes"""
    duration = end_time - start_time
    days = duration.days
    hours, remainder = divmod(duration.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    return {
        "days": days,
        "hours": hours,
        "minutes": minutes,
        "total_seconds": duration.total_seconds()
    }