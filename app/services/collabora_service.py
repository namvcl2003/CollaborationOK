# # import secrets
# # import httpx
# # from typing import Optional
# # from datetime import datetime, timedelta
from app.utils.datetime_utils import vietnam_now
# # from sqlalchemy.orm import Session
# # from app.models.workflow import CollaboraSession
# # from app.models.document import Document
# # from app.models.user import User
# # from app.config import settings

# # class CollaboraService:
# #     @staticmethod
# #     def generate_wopi_token(document_id: int, user_id: int) -> str:
# #         """Generate WOPI access token"""
# #         token = secrets.token_urlsafe(32)
# #         return f"{document_id}:{user_id}:{token}"
    
# #     @staticmethod
# #     def verify_wopi_token(token: str) -> tuple[int, int]:
# #         """Verify WOPI token and extract document_id and user_id"""
# #         try:
# #             parts = token.split(":")
# #             if len(parts) != 3:
# #                 return None, None
            
# #             document_id = int(parts[0])
# #             user_id = int(parts[1])
# #             return document_id, user_id
# #         except:
# #             return None, None
    
# #     @staticmethod
# #     def create_collabora_session(
# #         db: Session,
# #         document: Document,
# #         user: User,
# #         access_mode: str = "edit"
# #     ) -> CollaboraSession:
# #         """Create Collabora editing session"""
# #         # Generate WOPI access token
# #         wopi_token = CollaboraService.generate_wopi_token(
# #             document.DocumentId,
# #             user.UserId
# #         )
        
# #         # Create session
# #         session = CollaboraSession(
# #             DocumentId=document.DocumentId,
# #             UserId=user.UserId,
# #             CollaboraAccessToken=wopi_token,
# #             AccessMode=access_mode,
# #             IsActive=True,
# #             StartedAt=vietnam_now(),
# #             LastActivityAt=vietnam_now()
# #         )
        
# #         db.add(session)
# #         db.commit()
# #         db.refresh(session)
        
# #         return session
    
# #     # @staticmethod
# #     # def get_collabora_url(document: Document, access_token: str) -> str:
# #     #     """Get Collabora Online editor URL"""
# #     #     # Map file extensions to Collabora actions
# #     #     extension_map = {
# #     #         '.docx': 'word',
# #     #         '.doc': 'word',
# #     #         '.xlsx': 'cell',
# #     #         '.xls': 'cell',
# #     #         '.pptx': 'impress',
# #     #         '.ppt': 'impress'
# #     #     }
        
# #     #     action = extension_map.get(document.FileExtension.lower(), 'word')
        
# #     #     # Build WOPI URL
# #     #     wopi_src = f"{settings.COLLABORA_WOPI_URL}/files/{document.DocumentId}"
        
# #     #     # Build Collabora URL
# #     #     collabora_url = (
# #     #         f"{settings.COLLABORA_SERVER_URL}/loleaflet/{action}/html?"
# #     #         f"WOPISrc={wopi_src}&"
# #     #         f"access_token={access_token}"
# #     #     )
        
# #     #     return collabora_url


# #     @staticmethod
# #     def get_collabora_url(document: Document, access_token: str) -> str:
# #         """Get Collabora Online editor URL"""
# #         from urllib.parse import quote
        
# #         # Map file extensions
# #         extension_map = {
# #             '.docx': 'word',
# #             '.doc': 'word',
# #             '.xlsx': 'cell',
# #             '.xls': 'cell',
# #             '.pptx': 'impress',
# #             '.ppt': 'impress'
# #         }
        
# #         action = extension_map.get(document.FileExtension.lower(), 'word')
# #         wopi_src = f"{settings.COLLABORA_WOPI_URL}/files/{document.DocumentId}"
        
# #         # CRITICAL: Use /browser/{action}/html and properly encode
# #         collabora_url = (
# #             f"{settings.COLLABORA_SERVER_URL}/browser/{action}/html?"
# #             f"WOPISrc={quote(wopi_src, safe='')}&"
# #             f"access_token={access_token}"
# #         )
        
# #         return collabora_url
    
# #     @staticmethod
# #     def end_session(db: Session, session_id: int):
# #         """End Collabora session"""
# #         session = db.query(CollaboraSession).filter(
# #             CollaboraSession.SessionId == session_id
# #         ).first()
        
# #         if session:
# #             session.IsActive = False
# #             session.EndedAt = vietnam_now()
# #             db.commit()
    
# #     @staticmethod
# #     def update_session_activity(db: Session, session_id: int):
# #         """Update session last activity timestamp"""
# #         session = db.query(CollaboraSession).filter(
# #             CollaboraSession.SessionId == session_id
# #         ).first()
        
# #         if session:
# #             session.LastActivityAt = vietnam_now()
# #             db.commit()
    
# #     @staticmethod
# #     def get_active_session(
# #         db: Session,
# #         document_id: int,
# #         user_id: int
# #     ) -> Optional[CollaboraSession]:
# #         """Get active session for user and document"""
# #         return db.query(CollaboraSession).filter(
# #             CollaboraSession.DocumentId == document_id,
# #             CollaboraSession.UserId == user_id,
# #             CollaboraSession.IsActive == True
# #         ).first()

# import secrets
# from typing import Optional
# from datetime import datetime
# from sqlalchemy.orm import Session
# from app.models.workflow import CollaboraSession
# from app.models.document import Document
# from app.models.user import User
# from app.config import settings

# class CollaboraService:
#     @staticmethod
#     def generate_wopi_token(document_id: int, user_id: int) -> str:
#         """Generate WOPI access token"""
#         token = secrets.token_urlsafe(32)
#         return f"{document_id}:{user_id}:{token}"
    
#     @staticmethod
#     def verify_wopi_token(token: str) -> tuple[int, int]:
#         """Verify WOPI token and extract document_id and user_id"""
#         try:
#             parts = token.split(":")
#             if len(parts) != 3:
#                 return None, None
            
#             document_id = int(parts[0])
#             user_id = int(parts[1])
#             return document_id, user_id
#         except:
#             return None, None
    
#     @staticmethod
#     def create_collabora_session(
#         db: Session,
#         document: Document,
#         user: User,
#         access_mode: str = "edit"
#     ) -> CollaboraSession:
#         """Create Collabora editing session"""
#         # Generate WOPI access token
#         wopi_token = CollaboraService.generate_wopi_token(
#             document.DocumentId,
#             user.UserId
#         )
        
#         # Create session
#         session = CollaboraSession(
#             DocumentId=document.DocumentId,
#             UserId=user.UserId,
#             CollaboraAccessToken=wopi_token,
#             AccessMode=access_mode,
#             IsActive=True,
#             StartedAt=vietnam_now(),
#             LastActivityAt=vietnam_now()
#         )
        
#         db.add(session)
#         db.commit()
#         db.refresh(session)
        
#         return session
    
#     @staticmethod
#     def get_collabora_url(document: Document, access_token: str) -> str:
#         """
#         Get Collabora Online editor URL following WOPI standard
        
#         Format: http://collabora/loleaflet/dist/loleaflet.html?WOPISrc=<encoded_url>&access_token=<token>
        
#         NOT: /browser/word/html (this is wrong!)
#         """
#         from urllib.parse import quote
        
#         # Map file extensions to Collabora document types (for reference only)
#         extension_map = {
#             '.docx': 'word',
#             '.doc': 'word',
#             '.xlsx': 'cell',
#             '.xls': 'cell',
#             '.pptx': 'impress',
#             '.ppt': 'impress'
#         }
        
#         doc_type = extension_map.get(document.FileExtension.lower(), 'word')
        
#         # Build WOPISrc - URL that Collabora will call to get file info
#         # MUST use host.docker.internal since Collabora runs in Docker
#         wopi_src = f"{settings.COLLABORA_WOPI_URL}/files/{document.DocumentId}"
        
#         # CRITICAL: Use standard Collabora URL format
#         # /loleaflet/dist/loleaflet.html is the correct path
#         collabora_url = (
#             f"{settings.COLLABORA_SERVER_URL}/loleaflet/dist/loleaflet.html?"
#             f"WOPISrc={quote(wopi_src, safe='')}&"
#             f"access_token={access_token}&"
#             f"access_token_ttl=3600"
#         )
        
#         return collabora_url
    
#     @staticmethod
#     def end_session(db: Session, session_id: int):
#         """End Collabora session"""
#         session = db.query(CollaboraSession).filter(
#             CollaboraSession.SessionId == session_id
#         ).first()
        
#         if session:
#             session.IsActive = False
#             session.EndedAt = vietnam_now()
#             db.commit()
    
#     @staticmethod
#     def update_session_activity(db: Session, session_id: int):
#         """Update session last activity timestamp"""
#         session = db.query(CollaboraSession).filter(
#             CollaboraSession.SessionId == session_id
#         ).first()
        
#         if session:
#             session.LastActivityAt = vietnam_now()
#             db.commit()
    
#     @staticmethod
#     def get_active_session(
#         db: Session,
#         document_id: int,
#         user_id: int
#     ) -> Optional[CollaboraSession]:
#         """Get active session for user and document"""
#         return db.query(CollaboraSession).filter(
#             CollaboraSession.DocumentId == document_id,
#             CollaboraSession.UserId == user_id,
#             CollaboraSession.IsActive == True
#         ).first()


import secrets
import httpx
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.workflow import CollaboraSession
from app.models.document import Document
from app.models.user import User
from app.config import settings

class CollaboraService:
    @staticmethod
    def generate_wopi_token(document_id: int, user_id: int) -> str:
        """Generate WOPI access token"""
        token = secrets.token_urlsafe(32)
        return f"{document_id}:{user_id}:{token}"
    
    @staticmethod
    def verify_wopi_token(token: str) -> tuple[int, int]:
        """Verify WOPI token and extract document_id and user_id"""
        try:
            parts = token.split(":")
            if len(parts) != 3:
                return None, None
            
            document_id = int(parts[0])
            user_id = int(parts[1])
            return document_id, user_id
        except:
            return None, None
    
    @staticmethod
    def create_collabora_session(
        db: Session,
        document: Document,
        user: User,
        access_mode: str = "edit"
    ) -> CollaboraSession:
        """Create Collabora editing session"""
        # Generate WOPI access token
        wopi_token = CollaboraService.generate_wopi_token(
            document.DocumentId,
            user.UserId
        )
        
        # Create session
        session = CollaboraSession(
            DocumentId=document.DocumentId,
            UserId=user.UserId,
            CollaboraAccessToken=wopi_token,
            AccessMode=access_mode,
            IsActive=True,
            StartedAt=vietnam_now(),
            LastActivityAt=vietnam_now()
        )
        
        db.add(session)
        db.commit()
        db.refresh(session)
        
        return session
    
    @staticmethod
    def get_collabora_url(document: Document, access_token: str) -> str:
        """
        Get Collabora Online editor URL
        Theo hướng dẫn từ Google AI - sử dụng cấu trúc URL mới
        """
        # Build WOPI URL - sử dụng host.docker.internal để Collabora trong Docker có thể truy cập backend
        wopi_src = f"{settings.COLLABORA_WOPI_URL}/files/{document.DocumentId}"
        
        # Build Collabora URL theo cấu trúc mới: /browser/<version>/cool.html
        # Lưu ý: a246f9ab3c là version code, có thể lấy từ /hosting/discovery
        # Hoặc để tự động, nên gọi API discovery để lấy đúng version
        collabora_url = (
            f"{settings.COLLABORA_SERVER_URL}/browser/a246f9ab3c/cool.html?"
            f"WOPISrc={wopi_src}&"
            f"access_token={access_token}"
        )
        
        return collabora_url
    
    @staticmethod
    def get_collabora_discovery_url() -> str:
        """
        Lấy thông tin discovery từ Collabora để biết đúng version code
        Gọi endpoint này để lấy version code chính xác thay vì hardcode
        """
        try:
            response = httpx.get(
                f"{settings.COLLABORA_SERVER_URL}/hosting/discovery",
                timeout=5.0
            )
            if response.status_code == 200:
                # Parse XML để lấy urlsrc cho docx edit
                import xml.etree.ElementTree as ET
                root = ET.fromstring(response.content)
                
                # Tìm action edit cho docx
                for app in root.findall('.//app'):
                    for action in app.findall('.//action'):
                        if action.get('ext') == 'docx' and action.get('name') == 'edit':
                            urlsrc = action.get('urlsrc')
                            if urlsrc:
                                # Extract version code từ URL
                                # URL dạng: http://localhost:9980/browser/a246f9ab3c/cool.html?
                                parts = urlsrc.split('/browser/')
                                if len(parts) > 1:
                                    version = parts[1].split('/')[0]
                                    return version
            
            # Fallback về version mặc định
            return "a246f9ab3c"
        except:
            # Nếu có lỗi, dùng version mặc định
            return "a246f9ab3c"
    
    @staticmethod
    def end_session(db: Session, session_id: int):
        """End Collabora session"""
        session = db.query(CollaboraSession).filter(
            CollaboraSession.SessionId == session_id
        ).first()
        
        if session:
            session.IsActive = False
            session.EndedAt = vietnam_now()
            db.commit()
    
    @staticmethod
    def update_session_activity(db: Session, session_id: int):
        """Update session last activity timestamp"""
        session = db.query(CollaboraSession).filter(
            CollaboraSession.SessionId == session_id
        ).first()
        
        if session:
            session.LastActivityAt = vietnam_now()
            db.commit()
    
    @staticmethod
    def get_active_session(
        db: Session,
        document_id: int,
        user_id: int
    ) -> Optional[CollaboraSession]:
        """Get active session for user and document"""
        return db.query(CollaboraSession).filter(
            CollaboraSession.DocumentId == document_id,
            CollaboraSession.UserId == user_id,
            CollaboraSession.IsActive == True
        ).first()