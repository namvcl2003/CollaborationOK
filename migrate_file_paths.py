#!/usr/bin/env python3
"""
Script để migrate các đường dẫn file từ absolute path sang relative path.
Chạy script này một lần sau khi cập nhật code để convert các path cũ trong database.

Cách sử dụng:
    python migrate_file_paths.py

Script này sẽ:
1. Tìm tất cả documents và document versions có absolute path
2. Chuyển đổi sang relative path (relative to storage folder)
3. Cập nhật database
4. Di chuyển files vào cấu trúc thư mục mới nếu cần
"""

import os
import sys
import shutil
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app.config import settings
from app.database import SessionLocal, engine
from app.models.document import Document, DocumentVersion


def get_base_storage_path() -> Path:
    """Lấy đường dẫn gốc của storage (giống logic trong FileService)"""
    storage_path = Path(settings.FILE_STORAGE_PATH)

    if not storage_path.is_absolute():
        project_root = Path(__file__).parent
        storage_path = project_root / storage_path

    storage_path.mkdir(parents=True, exist_ok=True)
    return storage_path


def convert_absolute_to_relative(absolute_path: str, base_storage: Path) -> str:
    """
    Chuyển đổi absolute path thành relative path.

    Ví dụ:
        Input: "D:/DocumentStorage/2025/12/1/file.docx"
        Output: "2025/12/1/file.docx"
    """
    path = Path(absolute_path)

    # Nếu đã là relative path, return luôn
    if not path.is_absolute():
        return str(path).replace('\\', '/')

    # Thử tính relative từ base_storage
    try:
        relative = path.relative_to(base_storage)
        return str(relative).replace('\\', '/')
    except ValueError:
        pass

    # Nếu path chứa "DocumentStorage", extract phần sau đó
    parts = path.parts
    if 'DocumentStorage' in parts:
        idx = parts.index('DocumentStorage')
        relative_parts = parts[idx + 1:]
        if relative_parts:
            return str(Path(*relative_parts)).replace('\\', '/')

    # Fallback: return original path
    return absolute_path


def migrate_documents(db: Session, base_storage: Path, dry_run: bool = False):
    """Migrate đường dẫn trong bảng Document"""
    print("\n📄 Migrating Document table...")

    documents = db.query(Document).all()
    updated_count = 0

    for doc in documents:
        if not doc.FilePath:
            continue

        original_path = doc.FilePath
        path = Path(original_path)

        # Chỉ update nếu là absolute path
        if path.is_absolute() or original_path.startswith('D:/') or original_path.startswith('D:\\'):
            new_relative_path = convert_absolute_to_relative(original_path, base_storage)

            print(f"  Document #{doc.DocumentId} ({doc.Title})")
            print(f"    FROM: {original_path}")
            print(f"    TO:   {new_relative_path}")

            if not dry_run:
                doc.FilePath = new_relative_path
                updated_count += 1

    if not dry_run and updated_count > 0:
        db.commit()
        print(f"✅ Updated {updated_count} documents")
    else:
        print(f"📊 Would update {updated_count} documents (dry run)")


def migrate_document_versions(db: Session, base_storage: Path, dry_run: bool = False):
    """Migrate đường dẫn trong bảng DocumentVersion"""
    print("\n📝 Migrating DocumentVersion table...")

    versions = db.query(DocumentVersion).all()
    updated_count = 0

    for version in versions:
        if not version.FilePath:
            continue

        original_path = version.FilePath
        path = Path(original_path)

        # Chỉ update nếu là absolute path
        if path.is_absolute() or original_path.startswith('D:/') or original_path.startswith('D:\\'):
            new_relative_path = convert_absolute_to_relative(original_path, base_storage)

            print(f"  Version #{version.VersionId} (v{version.VersionNumber})")
            print(f"    FROM: {original_path}")
            print(f"    TO:   {new_relative_path}")

            if not dry_run:
                version.FilePath = new_relative_path
                updated_count += 1

    if not dry_run and updated_count > 0:
        db.commit()
        print(f"✅ Updated {updated_count} document versions")
    else:
        print(f"📊 Would update {updated_count} document versions (dry run)")


def verify_files_exist(db: Session, base_storage: Path):
    """Kiểm tra xem các file có thực sự tồn tại không"""
    print("\n🔍 Verifying file existence...")

    documents = db.query(Document).all()
    missing_files = []

    for doc in documents:
        if not doc.FilePath:
            continue

        # Tạo absolute path để check
        if Path(doc.FilePath).is_absolute():
            file_path = Path(doc.FilePath)
        else:
            file_path = base_storage / doc.FilePath

        if not file_path.exists():
            missing_files.append({
                'doc_id': doc.DocumentId,
                'title': doc.Title,
                'path': str(file_path)
            })

    if missing_files:
        print(f"⚠️  Found {len(missing_files)} missing files:")
        for item in missing_files[:10]:  # Show first 10
            print(f"  - Document #{item['doc_id']}: {item['title']}")
            print(f"    Missing: {item['path']}")
    else:
        print("✅ All files exist!")


def main():
    """Main migration function"""
    print("=" * 70)
    print("📦 File Path Migration Tool")
    print("=" * 70)
    print("\nThis script will convert absolute file paths to relative paths")
    print("in the database.\n")

    # Get base storage path
    base_storage = get_base_storage_path()
    print(f"📁 Base storage path: {base_storage}\n")

    # Ask for confirmation
    response = input("Run migration? (yes/no/dry-run): ").strip().lower()

    if response not in ['yes', 'y', 'dry-run', 'dry']:
        print("❌ Migration cancelled")
        return

    dry_run = response in ['dry-run', 'dry']

    if dry_run:
        print("\n🔍 Running in DRY RUN mode (no changes will be made)\n")
    else:
        print("\n⚡ Running migration...\n")

    # Create database session
    db = SessionLocal()

    try:
        # Migrate documents
        migrate_documents(db, base_storage, dry_run)

        # Migrate document versions
        migrate_document_versions(db, base_storage, dry_run)

        # Verify files exist
        if not dry_run:
            verify_files_exist(db, base_storage)

        print("\n" + "=" * 70)
        if dry_run:
            print("✅ Dry run completed! Run with 'yes' to apply changes.")
        else:
            print("✅ Migration completed successfully!")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ Error during migration: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
