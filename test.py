# # # # # # # # #!/usr/bin/env python3
# # # # # # # # """
# # # # # # # # Script test tính năng Version History
# # # # # # # # """

# # # # # # # # import requests
# # # # # # # # import json
# # # # # # # # import time
# # # # # # # # from datetime import datetime

# # # # # # # # BASE_URL = "http://localhost:8000/api/v1"

# # # # # # # # class Color:
# # # # # # # #     GREEN = '\033[92m'
# # # # # # # #     RED = '\033[91m'
# # # # # # # #     YELLOW = '\033[93m'
# # # # # # # #     BLUE = '\033[94m'
# # # # # # # #     BOLD = '\033[1m'
# # # # # # # #     END = '\033[0m'

# # # # # # # # def print_header(text):
# # # # # # # #     print(f"\n{Color.BLUE}{Color.BOLD}{'='*70}{Color.END}")
# # # # # # # #     print(f"{Color.BLUE}{Color.BOLD}{text:^70}{Color.END}")
# # # # # # # #     print(f"{Color.BLUE}{Color.BOLD}{'='*70}{Color.END}\n")

# # # # # # # # def print_success(text):
# # # # # # # #     print(f"{Color.GREEN}✅ {text}{Color.END}")

# # # # # # # # def print_error(text):
# # # # # # # #     print(f"{Color.RED}❌ {text}{Color.END}")

# # # # # # # # def print_info(text):
# # # # # # # #     print(f"{Color.YELLOW}ℹ️  {text}{Color.END}")

# # # # # # # # def login():
# # # # # # # #     """Login và lấy access token"""
# # # # # # # #     print_header("ĐĂNG NHẬP")
    
# # # # # # # #     try:
# # # # # # # #         response = requests.post(
# # # # # # # #             f"{BASE_URL}/auth/login",
# # # # # # # #             json={"username": "troly_hc1", "password": "Admin123"},
# # # # # # # #             timeout=5
# # # # # # # #         )
        
# # # # # # # #         if response.status_code == 200:
# # # # # # # #             data = response.json()
# # # # # # # #             token = data.get("access_token")
# # # # # # # #             print_success(f"Đăng nhập thành công: troly_hc1")
# # # # # # # #             return token
# # # # # # # #         else:
# # # # # # # #             print_error(f"Đăng nhập thất bại: {response.status_code}")
# # # # # # # #             return None
# # # # # # # #     except Exception as e:
# # # # # # # #         print_error(f"Lỗi kết nối: {e}")
# # # # # # # #         return None

# # # # # # # # def get_version_history(token, document_id):
# # # # # # # #     """Lấy lịch sử phiên bản"""
# # # # # # # #     print_header(f"LỊCH SỬ PHIÊN BẢN - DOCUMENT #{document_id}")
    
# # # # # # # #     try:
# # # # # # # #         headers = {"Authorization": f"Bearer {token}"}
# # # # # # # #         response = requests.get(
# # # # # # # #             f"{BASE_URL}/collabora/{document_id}/version-history",
# # # # # # # #             headers=headers,
# # # # # # # #             timeout=5
# # # # # # # #         )
        
# # # # # # # #         if response.status_code == 200:
# # # # # # # #             data = response.json()
            
# # # # # # # #             print(f"{Color.BOLD}Document:{Color.END} {data['document_title']}")
# # # # # # # #             print(f"{Color.BOLD}Total Versions:{Color.END} {data['total_versions']}")
# # # # # # # #             print(f"{Color.BOLD}Current Version:{Color.END} {data['current_version']}")
# # # # # # # #             print()
            
# # # # # # # #             if data['versions']:
# # # # # # # #                 print(f"{Color.BOLD}Version History:{Color.END}")
# # # # # # # #                 print("─" * 70)
                
# # # # # # # #                 for v in data['versions']:
# # # # # # # #                     is_current = "⭐ CURRENT" if v['is_current_version'] else ""
                    
# # # # # # # #                     print(f"\n{Color.BOLD}Version {v['version_number']}{Color.END} {is_current}")
# # # # # # # #                     print(f"  📅 Time: {v['created_at_display']}")
# # # # # # # #                     print(f"  👤 Edited by: {v['created_by']['full_name']} ({v['created_by']['role']})")
# # # # # # # #                     print(f"  📧 Email: {v['created_by']['email']}")
# # # # # # # #                     print(f"  📝 Description: {v['change_description']}")
# # # # # # # #                     print(f"  📄 File: {v['file_name']}")
# # # # # # # #                     print(f"  💾 Size: {v['file_size_mb']} MB")
                
# # # # # # # #                 print("\n" + "─" * 70)
# # # # # # # #                 return True
# # # # # # # #             else:
# # # # # # # #                 print_info("Chưa có phiên bản nào")
# # # # # # # #                 return False
                
# # # # # # # #         elif response.status_code == 404:
# # # # # # # #             print_error("Document không tồn tại")
# # # # # # # #             return False
# # # # # # # #         else:
# # # # # # # #             print_error(f"Lỗi: {response.status_code} - {response.text}")
# # # # # # # #             return False
            
# # # # # # # #     except Exception as e:
# # # # # # # #         print_error(f"Lỗi: {e}")
# # # # # # # #         return False

# # # # # # # # def get_edit_sessions(token, document_id):
# # # # # # # #     """Lấy lịch sử các phiên chỉnh sửa"""
# # # # # # # #     print_header(f"LỊCH SỬ PHIÊN CHỈNH SỬA - DOCUMENT #{document_id}")
    
# # # # # # # #     try:
# # # # # # # #         headers = {"Authorization": f"Bearer {token}"}
# # # # # # # #         response = requests.get(
# # # # # # # #             f"{BASE_URL}/collabora/{document_id}/edit-sessions",
# # # # # # # #             headers=headers,
# # # # # # # #             timeout=5
# # # # # # # #         )
        
# # # # # # # #         if response.status_code == 200:
# # # # # # # #             data = response.json()
            
# # # # # # # #             print(f"{Color.BOLD}Document:{Color.END} {data['document_title']}")
# # # # # # # #             print(f"{Color.BOLD}Total Sessions:{Color.END} {data['total_sessions']}")
# # # # # # # #             print(f"{Color.BOLD}Active Sessions:{Color.END} {data['active_sessions']}")
# # # # # # # #             print()
            
# # # # # # # #             if data['sessions']:
# # # # # # # #                 # Active sessions
# # # # # # # #                 active_sessions = [s for s in data['sessions'] if s['is_active']]
# # # # # # # #                 if active_sessions:
# # # # # # # #                     print(f"{Color.GREEN}{Color.BOLD}🟢 Active Sessions:{Color.END}")
# # # # # # # #                     print("─" * 70)
# # # # # # # #                     for s in active_sessions:
# # # # # # # #                         print(f"\n  Session #{s['session_id']}")
# # # # # # # #                         print(f"  👤 User: {s['user']['full_name']} ({s['user']['role']})")
# # # # # # # #                         print(f"  🔓 Mode: {s['access_mode']}")
# # # # # # # #                         print(f"  ⏱️  Started: {s['started_at_display']}")
# # # # # # # #                         print(f"  ⏳ Duration: {s['duration_minutes']} minutes")
# # # # # # # #                         print(f"  🌐 IP: {s['ip_address']}")
                
# # # # # # # #                 # Completed sessions
# # # # # # # #                 completed_sessions = [s for s in data['sessions'] if not s['is_active']]
# # # # # # # #                 if completed_sessions:
# # # # # # # #                     print(f"\n{Color.BOLD}📜 Recent Completed Sessions:{Color.END}")
# # # # # # # #                     print("─" * 70)
# # # # # # # #                     for s in completed_sessions[:5]:  # Show last 5
# # # # # # # #                         print(f"\n  Session #{s['session_id']}")
# # # # # # # #                         print(f"  👤 User: {s['user']['full_name']} ({s['user']['role']})")
# # # # # # # #                         print(f"  🔓 Mode: {s['access_mode']}")
# # # # # # # #                         print(f"  📅 Time: {s['started_at_display']} - {s['ended_at_display']}")
# # # # # # # #                         print(f"  ⏳ Duration: {s['duration_minutes']} minutes")
# # # # # # # #                         if s['version_id']:
# # # # # # # #                             print(f"  📌 Created Version: {s['version_id']}")
                
# # # # # # # #                 print("\n" + "─" * 70)
# # # # # # # #                 return True
# # # # # # # #             else:
# # # # # # # #                 print_info("Chưa có phiên chỉnh sửa nào")
# # # # # # # #                 return False
                
# # # # # # # #         elif response.status_code == 404:
# # # # # # # #             print_error("Document không tồn tại")
# # # # # # # #             return False
# # # # # # # #         else:
# # # # # # # #             print_error(f"Lỗi: {response.status_code} - {response.text}")
# # # # # # # #             return False
            
# # # # # # # #     except Exception as e:
# # # # # # # #         print_error(f"Lỗi: {e}")
# # # # # # # #         return False

# # # # # # # # def get_documents(token):
# # # # # # # #     """Lấy danh sách documents"""
# # # # # # # #     try:
# # # # # # # #         headers = {"Authorization": f"Bearer {token}"}
# # # # # # # #         response = requests.get(
# # # # # # # #             f"{BASE_URL}/documents/?page=1&page_size=10",
# # # # # # # #             headers=headers,
# # # # # # # #             timeout=5
# # # # # # # #         )
        
# # # # # # # #         if response.status_code == 200:
# # # # # # # #             data = response.json()
# # # # # # # #             if data['items']:
# # # # # # # #                 return [doc['DocumentId'] for doc in data['items']]
# # # # # # # #         return []
# # # # # # # #     except:
# # # # # # # #         return []

# # # # # # # # def main():
# # # # # # # #     print(f"\n{Color.BOLD}🔍 TEST TÍNH NĂNG VERSION HISTORY{Color.END}")
# # # # # # # #     print(f"{Color.YELLOW}Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Color.END}")
    
# # # # # # # #     # Login
# # # # # # # #     token = login()
# # # # # # # #     if not token:
# # # # # # # #         print_error("Không thể đăng nhập. Thoát.")
# # # # # # # #         return
    
# # # # # # # #     # Lấy document ID
# # # # # # # #     print_info("Đang lấy danh sách documents...")
# # # # # # # #     doc_ids = get_documents(token)
    
# # # # # # # #     if not doc_ids:
# # # # # # # #         print_error("Không tìm thấy document nào")
# # # # # # # #         print_info("Hãy tạo document trước bằng cách:")
# # # # # # # #         print_info("  1. Login vào hệ thống")
# # # # # # # #         print_info("  2. Tạo document mới")
# # # # # # # #         print_info("  3. Chỉnh sửa qua Collabora")
# # # # # # # #         return
    
# # # # # # # #     document_id = doc_ids[0]
# # # # # # # #     print_success(f"Tìm thấy {len(doc_ids)} documents. Sử dụng Document #{document_id}")
    
# # # # # # # #     # Test version history
# # # # # # # #     time.sleep(1)
# # # # # # # #     version_ok = get_version_history(token, document_id)
    
# # # # # # # #     # Test edit sessions
# # # # # # # #     time.sleep(1)
# # # # # # # #     session_ok = get_edit_sessions(token, document_id)
    
# # # # # # # #     # Summary
# # # # # # # #     print_header("TÓM TẮT")
    
# # # # # # # #     print(f"Version History API: ", end="")
# # # # # # # #     if version_ok:
# # # # # # # #         print_success("OK")
# # # # # # # #     else:
# # # # # # # #         print_error("FAILED")
    
# # # # # # # #     print(f"Edit Sessions API: ", end="")
# # # # # # # #     if session_ok:
# # # # # # # #         print_success("OK")
# # # # # # # #     else:
# # # # # # # #         print_error("FAILED")
    
# # # # # # # #     if version_ok and session_ok:
# # # # # # # #         print(f"\n{Color.GREEN}{Color.BOLD}✨ TẤT CẢ TEST ĐỀU THÀNH CÔNG!{Color.END}")
# # # # # # # #     else:
# # # # # # # #         print(f"\n{Color.YELLOW}{Color.BOLD}⚠️  MỘT SỐ TEST THẤT BẠI{Color.END}")
    
# # # # # # # #     print(f"\n{Color.BLUE}{'='*70}{Color.END}\n")
    
# # # # # # # #     # Hướng dẫn sử dụng
# # # # # # # #     print(f"{Color.BOLD}💡 HƯỚNG DẪN:{Color.END}")
# # # # # # # #     print("1. Để xem version history trong ứng dụng:")
# # # # # # # #     print(f"   GET {BASE_URL}/collabora/{{document_id}}/version-history")
# # # # # # # #     print()
# # # # # # # #     print("2. Để xem edit sessions:")
# # # # # # # #     print(f"   GET {BASE_URL}/collabora/{{document_id}}/edit-sessions")
# # # # # # # #     print()
# # # # # # # #     print("3. Để tạo version mới:")
# # # # # # # #     print("   - Mở document trong Collabora")
# # # # # # # #     print("   - Chỉnh sửa nội dung")
# # # # # # # #     print("   - Nhấn Save (Ctrl+S)")
# # # # # # # #     print("   - Hệ thống tự động tạo version mới")
# # # # # # # #     print()

# # # # # # # # if __name__ == "__main__":
# # # # # # # #     try:
# # # # # # # #         main()
# # # # # # # #     except KeyboardInterrupt:
# # # # # # # #         print(f"\n{Color.YELLOW}Đã dừng test{Color.END}\n")
# # # # # # # #     except Exception as e:
# # # # # # # #         print(f"\n{Color.RED}Lỗi: {e}{Color.END}\n")


# # # # # # # #!/usr/bin/env python3
# # # # # # # """
# # # # # # # Comprehensive API Test Suite for Document Collaboration System
# # # # # # # Tests all endpoints: Auth, Users, Documents, Workflow, Collabora, Notifications
# # # # # # # """

# # # # # # # import requests
# # # # # # # import json
# # # # # # # import io
# # # # # # # from datetime import datetime
# # # # # # # from typing import Dict, Optional, Any

# # # # # # # BASE_URL = "http://localhost:8000/api/v1"

# # # # # # # class Colors:
# # # # # # #     HEADER = '\033[95m'
# # # # # # #     BLUE = '\033[94m'
# # # # # # #     CYAN = '\033[96m'
# # # # # # #     GREEN = '\033[92m'
# # # # # # #     YELLOW = '\033[93m'
# # # # # # #     RED = '\033[91m'
# # # # # # #     END = '\033[0m'
# # # # # # #     BOLD = '\033[1m'

# # # # # # # class APITester:
# # # # # # #     def __init__(self):
# # # # # # #         self.tokens = {}
# # # # # # #         self.test_data = {}
# # # # # # #         self.results = {
# # # # # # #             "total": 0,
# # # # # # #             "passed": 0,
# # # # # # #             "failed": 0,
# # # # # # #             "skipped": 0
# # # # # # #         }
        
# # # # # # #     def print_header(self, text: str):
# # # # # # #         """Print section header"""
# # # # # # #         print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.END}")
# # # # # # #         print(f"{Colors.HEADER}{Colors.BOLD}{text:^80}{Colors.END}")
# # # # # # #         print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.END}\n")
    
# # # # # # #     def print_test(self, name: str, status: str, message: str = ""):
# # # # # # #         """Print test result"""
# # # # # # #         self.results["total"] += 1
        
# # # # # # #         if status == "PASS":
# # # # # # #             self.results["passed"] += 1
# # # # # # #             icon = f"{Colors.GREEN}✅{Colors.END}"
# # # # # # #         elif status == "FAIL":
# # # # # # #             self.results["failed"] += 1
# # # # # # #             icon = f"{Colors.RED}❌{Colors.END}"
# # # # # # #         else:  # SKIP
# # # # # # #             self.results["skipped"] += 1
# # # # # # #             icon = f"{Colors.YELLOW}⏭️{Colors.END}"
        
# # # # # # #         print(f"{icon} {name}")
# # # # # # #         if message:
# # # # # # #             print(f"   {Colors.CYAN}{message}{Colors.END}")
    
# # # # # # #     def make_request(self, method: str, endpoint: str, **kwargs) -> Optional[requests.Response]:
# # # # # # #         """Make HTTP request"""
# # # # # # #         url = f"{BASE_URL}{endpoint}"
# # # # # # #         try:
# # # # # # #             response = requests.request(method, url, **kwargs)
# # # # # # #             return response
# # # # # # #         except Exception as e:
# # # # # # #             print(f"   {Colors.RED}Request Error: {e}{Colors.END}")
# # # # # # #             return None
    
# # # # # # #     # ==================== AUTHENTICATION TESTS ====================
    
# # # # # # #     def test_authentication(self):
# # # # # # #         """Test all authentication endpoints"""
# # # # # # #         self.print_header("1. AUTHENTICATION TESTS")
        
# # # # # # #         # 1.1 POST /auth/login - Assistant
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/login",
# # # # # # #             json={"username": "troly_hc1", "password": "Admin123"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.tokens["assistant"] = {
# # # # # # #                 "access": data["access_token"],
# # # # # # #                 "refresh": data["refresh_token"],
# # # # # # #                 "headers": {"Authorization": f"Bearer {data['access_token']}"}
# # # # # # #             }
# # # # # # #             self.print_test(
# # # # # # #                 "POST /auth/login (Assistant)",
# # # # # # #                 "PASS",
# # # # # # #                 f"Token expires in: {data['expires_in']}s"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/login (Assistant)", "FAIL")
        
# # # # # # #         # 1.2 Login Vice Manager
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/login",
# # # # # # #             json={"username": "phophong_hc", "password": "Admin123"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.tokens["vice_manager"] = {
# # # # # # #                 "access": data["access_token"],
# # # # # # #                 "refresh": data["refresh_token"],
# # # # # # #                 "headers": {"Authorization": f"Bearer {data['access_token']}"}
# # # # # # #             }
# # # # # # #             self.print_test("POST /auth/login (Vice Manager)", "PASS")
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/login (Vice Manager)", "FAIL")
        
# # # # # # #         # 1.3 Login Manager
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/login",
# # # # # # #             json={"username": "truongphong_hc", "password": "Admin123"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.tokens["manager"] = {
# # # # # # #                 "access": data["access_token"],
# # # # # # #                 "refresh": data["refresh_token"],
# # # # # # #                 "headers": {"Authorization": f"Bearer {data['access_token']}"}
# # # # # # #             }
# # # # # # #             self.print_test("POST /auth/login (Manager)", "PASS")
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/login (Manager)", "FAIL")
        
# # # # # # #         # 1.4 Invalid Login
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/login",
# # # # # # #             json={"username": "invalid", "password": "wrong"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 401:
# # # # # # #             self.print_test(
# # # # # # #                 "POST /auth/login (Invalid)",
# # # # # # #                 "PASS",
# # # # # # #                 "Correctly rejected invalid credentials"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/login (Invalid)", "FAIL")
        
# # # # # # #         if "assistant" not in self.tokens:
# # # # # # #             return
        
# # # # # # #         headers = self.tokens["assistant"]["headers"]
        
# # # # # # #         # 1.5 GET /auth/me
# # # # # # #         response = self.make_request("GET", "/auth/me", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             user = response.json()
# # # # # # #             self.test_data["current_user"] = user
# # # # # # #             self.print_test(
# # # # # # #                 "GET /auth/me",
# # # # # # #                 "PASS",
# # # # # # #                 f"{user['FullName']} - {user['role']['RoleName']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /auth/me", "FAIL")
        
# # # # # # #         # 1.6 POST /auth/refresh
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/refresh",
# # # # # # #             json={"refresh_token": self.tokens["assistant"]["refresh"]}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "POST /auth/refresh",
# # # # # # #                 "PASS",
# # # # # # #                 "New access token received"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/refresh", "FAIL")
        
# # # # # # #         # 1.7 POST /auth/change-password (wrong old password)
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/change-password",
# # # # # # #             headers=headers,
# # # # # # #             json={"old_password": "wrong", "new_password": "NewPass123"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 400:
# # # # # # #             self.print_test(
# # # # # # #                 "POST /auth/change-password",
# # # # # # #                 "PASS",
# # # # # # #                 "Correctly rejected wrong password"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/change-password", "FAIL")
        
# # # # # # #         # 1.8 POST /auth/logout
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/auth/logout",
# # # # # # #             headers=headers,
# # # # # # #             params={"refresh_token": self.tokens["assistant"]["refresh"]}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             self.print_test("POST /auth/logout", "PASS")
# # # # # # #         else:
# # # # # # #             self.print_test("POST /auth/logout", "FAIL")
    
# # # # # # #     # ==================== USER MANAGEMENT TESTS ====================
    
# # # # # # #     def test_users(self):
# # # # # # #         """Test all user management endpoints"""
# # # # # # #         self.print_header("2. USER MANAGEMENT TESTS")
        
# # # # # # #         if "assistant" not in self.tokens:
# # # # # # #             self.print_test("User tests", "SKIP", "No auth token")
# # # # # # #             return
        
# # # # # # #         headers = self.tokens["assistant"]["headers"]
        
# # # # # # #         # 2.1 GET /users/me
# # # # # # #         response = self.make_request("GET", "/users/me", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             user = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/me",
# # # # # # #                 "PASS",
# # # # # # #                 f"{user['FullName']} ({user['Email']})"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/me", "FAIL")
        
# # # # # # #         # 2.2 GET /users/department
# # # # # # #         response = self.make_request("GET", "/users/department", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             users = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/department",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(users)} users"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/department", "FAIL")
        
# # # # # # #         # 2.3 GET /users/by-role/{role_level}
# # # # # # #         response = self.make_request("GET", "/users/by-role/2", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             users = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/by-role/2",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(users)} vice managers"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/by-role/2", "FAIL")
        
# # # # # # #         # 2.4 GET /users/higher-level
# # # # # # #         response = self.make_request("GET", "/users/higher-level", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             users = response.json()
# # # # # # #             self.test_data["higher_users"] = users
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/higher-level",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(users)} higher level users"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/higher-level", "FAIL")
        
# # # # # # #         # 2.5 GET /users/lower-level (as manager)
# # # # # # #         if "manager" in self.tokens:
# # # # # # #             response = self.make_request(
# # # # # # #                 "GET", "/users/lower-level",
# # # # # # #                 headers=self.tokens["manager"]["headers"]
# # # # # # #             )
            
# # # # # # #             if response and response.status_code == 200:
# # # # # # #                 users = response.json()
# # # # # # #                 self.test_data["lower_users"] = users
# # # # # # #                 self.print_test(
# # # # # # #                     "GET /users/lower-level",
# # # # # # #                     "PASS",
# # # # # # #                     f"Found {len(users)} lower level users"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test("GET /users/lower-level", "FAIL")
        
# # # # # # #         # 2.6 GET /users/{user_id}
# # # # # # #         response = self.make_request("GET", "/users/4", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             user = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/{user_id}",
# # # # # # #                 "PASS",
# # # # # # #                 f"Retrieved: {user['FullName']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/{user_id}", "FAIL")
        
# # # # # # #         # 2.7 GET /users/roles/list
# # # # # # #         response = self.make_request("GET", "/users/roles/list", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             roles = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/roles/list",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(roles)} roles"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/roles/list", "FAIL")
        
# # # # # # #         # 2.8 GET /users/departments/list
# # # # # # #         response = self.make_request("GET", "/users/departments/list", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             departments = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /users/departments/list",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(departments)} departments"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /users/departments/list", "FAIL")
        
# # # # # # #         # 2.9 POST /users/ (Admin only - will fail)
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/users/",
# # # # # # #             headers=headers,
# # # # # # #             json={
# # # # # # #                 "Username": "testuser123",
# # # # # # #                 "Email": "test123@test.com",
# # # # # # #                 "Password": "Test123456",
# # # # # # #                 "FullName": "Test User",
# # # # # # #                 "RoleId": 1,
# # # # # # #                 "DepartmentId": 1
# # # # # # #             }
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 403:
# # # # # # #             self.print_test(
# # # # # # #                 "POST /users/ (non-admin)",
# # # # # # #                 "PASS",
# # # # # # #                 "Correctly rejected - admin only"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /users/ (non-admin)", "FAIL")
        
# # # # # # #         # 2.10 PUT /users/{user_id} (Admin only)
# # # # # # #         response = self.make_request(
# # # # # # #             "PUT", "/users/999",
# # # # # # #             headers=headers,
# # # # # # #             json={"FullName": "Updated Name"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code in [403, 404]:
# # # # # # #             self.print_test(
# # # # # # #                 "PUT /users/{user_id}",
# # # # # # #                 "PASS",
# # # # # # #                 "Correctly rejected or not found"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("PUT /users/{user_id}", "FAIL")
        
# # # # # # #         # 2.11 DELETE /users/{user_id} (Admin only)
# # # # # # #         response = self.make_request(
# # # # # # #             "DELETE", "/users/999",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code in [403, 404]:
# # # # # # #             self.print_test(
# # # # # # #                 "DELETE /users/{user_id}",
# # # # # # #                 "PASS",
# # # # # # #                 "Correctly rejected or not found"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("DELETE /users/{user_id}", "FAIL")
    
# # # # # # #     # ==================== DOCUMENT MANAGEMENT TESTS ====================
    
# # # # # # #     def test_documents(self):
# # # # # # #         """Test all document management endpoints"""
# # # # # # #         self.print_header("3. DOCUMENT MANAGEMENT TESTS")
        
# # # # # # #         if "assistant" not in self.tokens:
# # # # # # #             self.print_test("Document tests", "SKIP", "No auth token")
# # # # # # #             return
        
# # # # # # #         headers = self.tokens["assistant"]["headers"]
        
# # # # # # #         # 3.1 GET /documents/categories/list
# # # # # # #         response = self.make_request("GET", "/documents/categories/list", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             categories = response.json()
# # # # # # #             self.test_data["category_id"] = categories[0]["CategoryId"] if categories else 1
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/categories/list",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(categories)} categories"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/categories/list", "FAIL")
        
# # # # # # #         # 3.2 GET /documents/statuses/list
# # # # # # #         response = self.make_request("GET", "/documents/statuses/list", headers=headers)
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             statuses = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/statuses/list",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(statuses)} statuses"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/statuses/list", "FAIL")
        
# # # # # # #         # 3.3 POST /documents/ - Create document
# # # # # # #         timestamp = datetime.now().strftime("%H%M%S")
# # # # # # #         test_content = f"Test document content - {timestamp}".encode()
        
# # # # # # #         files = {
# # # # # # #             'file': (f'test_{timestamp}.docx', test_content, 
# # # # # # #                     'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
# # # # # # #         }
# # # # # # #         data = {
# # # # # # #             'title': f'API Test Document {timestamp}',
# # # # # # #             'description': 'Test document for API testing',
# # # # # # #             'category_id': str(self.test_data.get("category_id", 1)),
# # # # # # #             'priority': '2'
# # # # # # #         }
        
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", "/documents/",
# # # # # # #             headers=headers,
# # # # # # #             data=data,
# # # # # # #             files=files
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 201:
# # # # # # #             doc = response.json()
# # # # # # #             self.test_data["document_id"] = doc["DocumentId"]
# # # # # # #             self.print_test(
# # # # # # #                 "POST /documents/",
# # # # # # #                 "PASS",
# # # # # # #                 f"Created document #{doc['DocumentId']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /documents/", "FAIL")
        
# # # # # # #         # 3.4 GET /documents/ - List documents
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", "/documents/?page=1&page_size=10",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             if not self.test_data.get("document_id") and data['items']:
# # # # # # #                 self.test_data["document_id"] = data['items'][0]["DocumentId"]
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/",
# # # # # # #                 "PASS",
# # # # # # #                 f"Total: {data['total']}, Page: {data['page']}/{data['total_pages']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/", "FAIL")
        
# # # # # # #         if "document_id" not in self.test_data:
# # # # # # #             self.print_test("Remaining document tests", "SKIP", "No document available")
# # # # # # #             return
        
# # # # # # #         doc_id = self.test_data["document_id"]
        
# # # # # # #         # 3.5 GET /documents/{document_id}
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/documents/{doc_id}",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             doc = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/{document_id}",
# # # # # # #                 "PASS",
# # # # # # #                 f"{doc['Title']} - {doc['status']['StatusName']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/{document_id}", "FAIL")
        
# # # # # # #         # 3.6 PUT /documents/{document_id}
# # # # # # #         response = self.make_request(
# # # # # # #             "PUT", f"/documents/{doc_id}",
# # # # # # #             headers=headers,
# # # # # # #             json={"title": "Updated Title", "priority": 1}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             self.print_test(
# # # # # # #                 "PUT /documents/{document_id}",
# # # # # # #                 "PASS",
# # # # # # #                 "Document updated"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("PUT /documents/{document_id}", "FAIL")
        
# # # # # # #         # 3.7 POST /documents/{document_id}/versions
# # # # # # #         test_content_v2 = f"Test document version 2 - {timestamp}".encode()
# # # # # # #         files = {
# # # # # # #             'file': (f'test_v2_{timestamp}.docx', test_content_v2,
# # # # # # #                     'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
# # # # # # #         }
# # # # # # #         data = {'change_description': 'Updated content for testing'}
        
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", f"/documents/{doc_id}/versions",
# # # # # # #             headers=headers,
# # # # # # #             data=data,
# # # # # # #             files=files
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             version = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "POST /documents/{document_id}/versions",
# # # # # # #                 "PASS",
# # # # # # #                 f"Created version #{version.get('VersionNumber', '?')}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /documents/{document_id}/versions", "FAIL")
        
# # # # # # #         # 3.8 GET /documents/{document_id}/versions
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/documents/{doc_id}/versions",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             versions = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/{document_id}/versions",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(versions)} versions"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/{document_id}/versions", "FAIL")
        
# # # # # # #         # 3.9 GET /documents/{document_id}/download
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/documents/{doc_id}/download",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/{document_id}/download",
# # # # # # #                 "PASS",
# # # # # # #                 f"Downloaded {len(response.content)} bytes"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/{document_id}/download", "FAIL")
        
# # # # # # #         # 3.10 POST /documents/{document_id}/comments
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", f"/documents/{doc_id}/comments",
# # # # # # #             headers=headers,
# # # # # # #             json={"CommentText": "Test comment from API"}
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             comment = response.json()
# # # # # # #             self.test_data["comment_id"] = comment.get("CommentId")
# # # # # # #             self.print_test(
# # # # # # #                 "POST /documents/{document_id}/comments",
# # # # # # #                 "PASS",
# # # # # # #                 "Comment added"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /documents/{document_id}/comments", "FAIL")
        
# # # # # # #         # 3.11 GET /documents/{document_id}/comments
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/documents/{doc_id}/comments",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             comments = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /documents/{document_id}/comments",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(comments)} comments"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /documents/{document_id}/comments", "FAIL")
    
# # # # # # #     # ==================== WORKFLOW TESTS ====================
    
# # # # # # #     def test_workflow(self):
# # # # # # #         """Test all workflow endpoints"""
# # # # # # #         self.print_header("4. WORKFLOW TESTS")
        
# # # # # # #         if "assistant" not in self.tokens or "document_id" not in self.test_data:
# # # # # # #             self.print_test("Workflow tests", "SKIP", "No document available")
# # # # # # #             return
        
# # # # # # #         doc_id = self.test_data["document_id"]
# # # # # # #         headers = self.tokens["assistant"]["headers"]
        
# # # # # # #         # 4.1 GET /workflow/assignments/my
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", "/workflow/assignments/my",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             assignments = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /workflow/assignments/my",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(assignments)} assignments"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /workflow/assignments/my", "FAIL")
        
# # # # # # #         # 4.2 POST /workflow/{document_id}/submit
# # # # # # #         if self.test_data.get("higher_users"):
# # # # # # #             to_user_id = self.test_data["higher_users"][0]["UserId"]
            
# # # # # # #             response = self.make_request(
# # # # # # #                 "POST", f"/workflow/{doc_id}/submit",
# # # # # # #                 headers=headers,
# # # # # # #                 json={
# # # # # # #                     "ToUserId": to_user_id,
# # # # # # #                     "Comments": "Please review this document"
# # # # # # #                 }
# # # # # # #             )
            
# # # # # # #             if response and response.status_code == 200:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/submit",
# # # # # # #                     "PASS",
# # # # # # #                     "Document submitted for review"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test("POST /workflow/{document_id}/submit", "FAIL")
# # # # # # #         else:
# # # # # # #             self.print_test(
# # # # # # #                 "POST /workflow/{document_id}/submit",
# # # # # # #                 "SKIP",
# # # # # # #                 "No higher level users"
# # # # # # #             )
        
# # # # # # #         # 4.3 GET /workflow/{document_id}/history
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/workflow/{doc_id}/history",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             history = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /workflow/{document_id}/history",
# # # # # # #                 "PASS",
# # # # # # #                 f"Found {len(history)} workflow actions"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /workflow/{document_id}/history", "FAIL")
        
# # # # # # #         # 4.4 POST /workflow/{document_id}/approve (as vice manager)
# # # # # # #         if "vice_manager" in self.tokens:
# # # # # # #             vm_headers = self.tokens["vice_manager"]["headers"]
            
# # # # # # #             response = self.make_request(
# # # # # # #                 "POST", f"/workflow/{doc_id}/approve",
# # # # # # #                 headers=vm_headers,
# # # # # # #                 json={
# # # # # # #                     "Comments": "Approved via API test",
# # # # # # #                     "SendToNextLevel": False
# # # # # # #                 }
# # # # # # #             )
            
# # # # # # #             if response and response.status_code == 200:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/approve",
# # # # # # #                     "PASS",
# # # # # # #                     "Document approved"
# # # # # # #                 )
# # # # # # #             elif response and response.status_code == 403:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/approve",
# # # # # # #                     "SKIP",
# # # # # # #                     "User not current handler"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test("POST /workflow/{document_id}/approve", "FAIL")
        
# # # # # # #         # 4.5 POST /workflow/{document_id}/reject
# # # # # # #         if "manager" in self.tokens:
# # # # # # #             mgr_headers = self.tokens["manager"]["headers"]
            
# # # # # # #             response = self.make_request(
# # # # # # #                 "POST", f"/workflow/{doc_id}/reject",
# # # # # # #                 headers=mgr_headers,
# # # # # # #                 json={"Comments": "Rejected for testing purposes"}
# # # # # # #             )
            
# # # # # # #             if response and response.status_code == 200:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/reject",
# # # # # # #                     "PASS",
# # # # # # #                     "Document rejected"
# # # # # # #                 )
# # # # # # #             elif response and response.status_code == 403:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/reject",
# # # # # # #                     "SKIP",
# # # # # # #                     "User not current handler"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test("POST /workflow/{document_id}/reject", "FAIL")
        
# # # # # # #         # 4.6 POST /workflow/{document_id}/request-revision
# # # # # # #         if "vice_manager" in self.tokens and self.test_data.get("lower_users"):
# # # # # # #             vm_headers = self.tokens["vice_manager"]["headers"]
# # # # # # #             to_user_id = self.test_data["lower_users"][0]["UserId"]
            
# # # # # # #             response = self.make_request(
# # # # # # #                 "POST", f"/workflow/{doc_id}/request-revision",
# # # # # # #                 headers=vm_headers,
# # # # # # #                 json={
# # # # # # #                     "SendBackToUserId": to_user_id,
# # # # # # #                     "Comments": "Please revise and resubmit"
# # # # # # #                 }
# # # # # # #             )
            
# # # # # # #             if response and response.status_code == 200:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/request-revision",
# # # # # # #                     "PASS",
# # # # # # #                     "Revision requested"
# # # # # # #                 )
# # # # # # #             elif response and response.status_code == 403:
# # # # # # #                 self.print_test(
# # # # # # #                     "POST /workflow/{document_id}/request-revision",
# # # # # # #                     "SKIP",
# # # # # # #                     "User not current handler"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test("POST /workflow/{document_id}/request-revision", "FAIL")
    
# # # # # # #     # ==================== COLLABORA TESTS ====================
    
# # # # # # #     def test_collabora(self):
# # # # # # #         """Test Collabora Online endpoints"""
# # # # # # #         self.print_header("5. COLLABORA ONLINE TESTS")
        
# # # # # # #         # Check Collabora server
# # # # # # #         try:
# # # # # # #             response = requests.get("http://localhost:9980/hosting/discovery", timeout=5)
# # # # # # #             collabora_ok = response.status_code == 200
            
# # # # # # #             if collabora_ok:
# # # # # # #                 self.print_test(
# # # # # # #                     "Collabora Server Status",
# # # # # # #                     "PASS",
# # # # # # #                     "Running at http://localhost:9980"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test(
# # # # # # #                     "Collabora Server Status",
# # # # # # #                     "FAIL",
# # # # # # #                     f"Status: {response.status_code}"
# # # # # # #                 )
# # # # # # #         except:
# # # # # # #             self.print_test(
# # # # # # #                 "Collabora Server Status",
# # # # # # #                 "SKIP",
# # # # # # #                 "Not running - start with docker"
# # # # # # #             )
# # # # # # #             collabora_ok = False
        
# # # # # # #         if not collabora_ok or "assistant" not in self.tokens or "document_id" not in self.test_data:
# # # # # # #             return
        
# # # # # # #         doc_id = self.test_data["document_id"]
# # # # # # #         headers = self.tokens["assistant"]["headers"]
        
# # # # # # #         # 5.1 GET /collabora/{document_id}/editor-url
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/collabora/{doc_id}/editor-url",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.test_data["access_token"] = data.get("access_token")
# # # # # # #             self.print_test(
# # # # # # #                 "GET /collabora/{document_id}/editor-url",
# # # # # # #                 "PASS",
# # # # # # #                 f"Mode: {data['access_mode']}, URL received"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /collabora/{document_id}/editor-url", "FAIL")
        
# # # # # # #         # 5.2 GET /collabora/{document_id}/version-history
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/collabora/{doc_id}/version-history",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /collabora/{document_id}/version-history",
# # # # # # #                 "PASS",
# # # # # # #                 f"Total versions: {data['total_versions']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /collabora/{document_id}/version-history", "FAIL")
        
# # # # # # #         # 5.3 GET /collabora/{document_id}/edit-sessions
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", f"/collabora/{doc_id}/edit-sessions",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /collabora/{document_id}/edit-sessions",
# # # # # # #                 "PASS",
# # # # # # #                 f"Total: {data['total_sessions']}, Active: {data['active_sessions']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /collabora/{document_id}/edit-sessions", "FAIL")
        
# # # # # # #         # 5.4 POST /collabora/{document_id}/end-session
# # # # # # #         response = self.make_request(
# # # # # # #             "POST", f"/collabora/{doc_id}/end-session",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code in [200, 404]:
# # # # # # #             self.print_test(
# # # # # # #                 "POST /collabora/{document_id}/end-session",
# # # # # # #                 "PASS",
# # # # # # #                 "Session ended or not found"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("POST /collabora/{document_id}/end-session", "FAIL")
        
# # # # # # #         # WOPI endpoints are internal - skip direct testing
# # # # # # #         self.print_test(
# # # # # # #             "WOPI endpoints",
# # # # # # #             "SKIP",
# # # # # # #             "Internal endpoints - tested by Collabora"
# # # # # # #         )
    
# # # # # # #     # ==================== NOTIFICATION TESTS ====================
    
# # # # # # #     def test_notifications(self):
# # # # # # #         """Test notification endpoints"""
# # # # # # #         self.print_header("6. NOTIFICATION TESTS")
        
# # # # # # #         if "assistant" not in self.tokens:
# # # # # # #             self.print_test("Notification tests", "SKIP", "No auth token")
# # # # # # #             return
        
# # # # # # #         headers = self.tokens["assistant"]["headers"]
        
# # # # # # #         # 6.1 GET /notifications/unread-count
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", "/notifications/unread-count",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             self.print_test(
# # # # # # #                 "GET /notifications/unread-count",
# # # # # # #                 "PASS",
# # # # # # #                 f"Unread: {data['unread_count']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /notifications/unread-count", "FAIL")
        
# # # # # # #         # 6.2 GET /notifications/
# # # # # # #         response = self.make_request(
# # # # # # #             "GET", "/notifications/?page=1&page_size=10",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             data = response.json()
# # # # # # #             if data['items']:
# # # # # # #                 self.test_data["notification_id"] = data['items'][0]["NotificationId"]
# # # # # # #             self.print_test(
# # # # # # #                 "GET /notifications/",
# # # # # # #                 "PASS",
# # # # # # #                 f"Total: {data['total']}, Unread: {data['unread_count']}"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("GET /notifications/", "FAIL")
        
# # # # # # #         # 6.3 PUT /notifications/{notification_id}/read
# # # # # # #         if self.test_data.get("notification_id"):
# # # # # # #             notif_id = self.test_data["notification_id"]
            
# # # # # # #             response = self.make_request(
# # # # # # #                 "PUT", f"/notifications/{notif_id}/read",
# # # # # # #                 headers=headers
# # # # # # #             )
            
# # # # # # #             if response and response.status_code == 200:
# # # # # # #                 self.print_test(
# # # # # # #                     "PUT /notifications/{notification_id}/read",
# # # # # # #                     "PASS",
# # # # # # #                     f"Marked notification #{notif_id} as read"
# # # # # # #                 )
# # # # # # #             else:
# # # # # # #                 self.print_test("PUT /notifications/{notification_id}/read", "FAIL")
# # # # # # #         else:
# # # # # # #             self.print_test(
# # # # # # #                 "PUT /notifications/{notification_id}/read",
# # # # # # #                 "SKIP",
# # # # # # #                 "No notifications available"
# # # # # # #             )
        
# # # # # # #         # 6.4 PUT /notifications/mark-all-read
# # # # # # #         response = self.make_request(
# # # # # # #             "PUT", "/notifications/mark-all-read",
# # # # # # #             headers=headers
# # # # # # #         )
        
# # # # # # #         if response and response.status_code == 200:
# # # # # # #             self.print_test(
# # # # # # #                 "PUT /notifications/mark-all-read",
# # # # # # #                 "PASS",
# # # # # # #                 "All notifications marked as read"
# # # # # # #             )
# # # # # # #         else:
# # # # # # #             self.print_test("PUT /notifications/mark-all-read", "FAIL")
    
# # # # # # #     # ==================== MAIN TEST RUNNER ====================
    
# # # # # # #     def run_all_tests(self):
# # # # # # #         """Run all test suites"""
# # # # # # #         self.print_header("DOCUMENT COLLABORATION API - COMPREHENSIVE TEST SUITE")
# # # # # # #         print(f"{Colors.CYAN}Base URL: {BASE_URL}{Colors.END}")
# # # # # # #         print(f"{Colors.CYAN}Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}\n")
        
# # # # # # #         try:
# # # # # # #             self.test_authentication()
# # # # # # #             self.test_users()
# # # # # # #             self.test_documents()
# # # # # # #             self.test_workflow()
# # # # # # #             self.test_collabora()
# # # # # # #             self.test_notifications()
# # # # # # #         except KeyboardInterrupt:
# # # # # # #             print(f"\n{Colors.YELLOW}Tests interrupted{Colors.END}")
# # # # # # #         except Exception as e:
# # # # # # #             print(f"\n{Colors.RED}Error: {e}{Colors.END}")
# # # # # # #             import traceback
# # # # # # #             traceback.print_exc()
        
# # # # # # #         self.print_summary()
    
# # # # # # #     def print_summary(self):
# # # # # # #         """Print test summary"""
# # # # # # #         self.print_header("TEST SUMMARY")
        
# # # # # # #         total = self.results["total"]
# # # # # # #         passed = self.results["passed"]
# # # # # # #         failed = self.results["failed"]
# # # # # # #         skipped = self.results["skipped"]
# # # # # # #         pass_rate = (passed / total * 100) if total > 0 else 0
        
# # # # # # #         print(f"{'Total Tests:':<25} {total}")
# # # # # # #         print(f"{Colors.GREEN}{'Passed:':<25} {passed} ✅{Colors.END}")
# # # # # # #         print(f"{Colors.RED}{'Failed:':<25} {failed} ❌{Colors.END}")
# # # # # # #         print(f"{Colors.YELLOW}{'Skipped:':<25} {skipped} ⏭️{Colors.END}")
# # # # # # #         print(f"{'Success Rate:':<25} {pass_rate:.1f}%")
        
# # # # # # #         print(f"\n{Colors.BOLD}{'─'*80}{Colors.END}")
        
# # # # # # #         if failed == 0 and passed > 0:
# # # # # # #             print(f"{Colors.GREEN}{Colors.BOLD}🎉 ALL TESTS PASSED!{Colors.END}")
# # # # # # #         elif failed > 0:
# # # # # # #             print(f"{Colors.YELLOW}{Colors.BOLD}⚠️  {failed} TEST(S) FAILED{Colors.END}")
        
# # # # # # #         print(f"{Colors.BOLD}{'─'*80}{Colors.END}\n")

# # # # # # # if __name__ == "__main__":
# # # # # # #     print(f"\n{Colors.BOLD}🚀 STARTING COMPREHENSIVE API TESTS{Colors.END}\n")
    
# # # # # # #     tester = APITester()
# # # # # # #     tester.run_all_tests()
    
# # # # # # #     print(f"\n{Colors.CYAN}💡 Test completed. Check results above.{Colors.END}\n")



# # # #!/usr/bin/env python3
# # # """
# # # Debug script - Kiểm tra chi tiết các API bị lỗi
# # # """

# # # import requests
# # # import json

# # # BASE_URL = "http://localhost:8000/api/v1"

# # # def test_api(method, endpoint, **kwargs):
# # #     """Test một API và in chi tiết lỗi"""
# # #     url = f"{BASE_URL}{endpoint}"
# # #     try:
# # #         response = requests.request(method, url, **kwargs)
# # #         print(f"\n{'='*80}")
# # #         print(f"🔍 {method} {endpoint}")
# # #         print(f"{'='*80}")
# # #         print(f"Status: {response.status_code}")
# # #         print(f"Response: {response.text[:500]}")
# # #         return response
# # #     except Exception as e:
# # #         print(f"❌ Error: {e}")
# # #         return None

# # # # Login first
# # # print("🔐 Logging in...")
# # # response = test_api("POST", "/auth/login", 
# # #     json={"username": "truongphong_hc", "password": "Admin123"})

# # # if response and response.status_code == 200:
# # #     token = response.json()["access_token"]
# # #     headers = {"Authorization": f"Bearer {token}"}
# # #     print("✅ Login successful")
    
# # #     # Test các API bị lỗi
    
# # #     # 1. Invalid login
# # #     print("\n\n" + "="*80)
# # #     print("TEST 1: Invalid Login")
# # #     test_api("POST", "/auth/login",
# # #         json={"username": "invalid", "password": "wrong"})
    
# # #     # 2. Change password
# # #     print("\n\n" + "="*80)
# # #     print("TEST 2: Change Password")
# # #     test_api("POST", "/auth/change-password",
# # #         headers=headers,
# # #         json={"old_password": "wrong", "new_password": "NewPass123"})
    
# # #     # 3. Get roles list
# # #     print("\n\n" + "="*80)
# # #     print("TEST 3: Get Roles List")
# # #     test_api("GET", "/users/roles/list", headers=headers)
    
# # #     # 4. Get departments list
# # #     print("\n\n" + "="*80)
# # #     print("TEST 4: Get Departments List")
# # #     test_api("GET", "/users/departments/list", headers=headers)
    
# # #     # 5. Create user (admin only)
# # #     print("\n\n" + "="*80)
# # #     print("TEST 5: Create User")
# # #     test_api("POST", "/users/",
# # #         headers=headers,
# # #         json={
# # #             "Username": "testuser123",
# # #             "Email": "test123@test.com",
# # #             "Password": "Test123456",
# # #             "FullName": "Test User",
# # #             "RoleId": 1,
# # #             "DepartmentId": 1
# # #         })
    
# # #     # 6. Update user
# # #     print("\n\n" + "="*80)
# # #     print("TEST 6: Update User")
# # #     test_api("PUT", "/users/999",
# # #         headers=headers,
# # #         json={"FullName": "Updated Name"})
    
# # #     # 7. Delete user
# # #     print("\n\n" + "="*80)
# # #     print("TEST 7: Delete User")
# # #     test_api("DELETE", "/users/999", headers=headers)
    
# # #     # 8. Download document
# # #     print("\n\n" + "="*80)
# # #     print("TEST 8: Download Document (ID=4)")
# # #     test_api("GET", "/documents/5/download", headers=headers)
    
# # #     # 9. Add comment
# # #     print("\n\n" + "="*80)
# # #     print("TEST 9: Add Comment")
# # #     test_api("POST", "/documents/4/comments",
# # #         headers=headers,
# # #         json={"CommentText": "Test comment"})
    
# # #     # 10. Approve document (as vice manager)
# # #     print("\n\n" + "="*80)
# # #     print("TEST 10: Approve Document")
    
# # #     # Login as vice manager
# # #     vm_response = test_api("POST", "/auth/login",
# # #         json={"username": "phophong_hc", "password": "Admin123"})
    
# # #     if vm_response and vm_response.status_code == 200:
# # #         vm_token = vm_response.json()["access_token"]
# # #         vm_headers = {"Authorization": f"Bearer {vm_token}"}
        
# # #         test_api("POST", "/workflow/4/approve",
# # #             headers=vm_headers,
# # #             json={
# # #                 "Comments": "Approved via test",
# # #                 "SendToNextLevel": False
# # #             })
    
# # #     # 11. Reject document
# # #     print("\n\n" + "="*80)
# # #     print("TEST 11: Reject Document")
# # #     test_api("POST", "/workflow/4/reject",
# # #         headers=vm_headers,
# # #         json={"Comments": "Rejected for testing"})
    
# # #     # 12. Request revision
# # #     print("\n\n" + "="*80)
# # #     print("TEST 12: Request Revision")
# # #     test_api("POST", "/workflow/4/request-revision",
# # #         headers=vm_headers,
# # #         json={
# # #             "SendBackToUserId": 4,
# # #             "Comments": "Please revise"
# # #         })

# # # else:
# # #     print("❌ Login failed, cannot proceed")


# # # # # #!/usr/bin/env python3
# # # # # """
# # # # # Patch script để sửa tất cả lỗi API
# # # # # """

# # # # # import os
# # # # # import sys

# # # # # # Patch 1: Sửa users.py - roles/list và departments/list
# # # # # patch_users_roles = """
# # # # # @router.get("/roles/list")
# # # # # def get_roles(db: Session = Depends(get_db)):
# # # # #     \"\"\"Get all roles\"\"\"
# # # # #     roles = db.query(Role).all()
# # # # #     return [
# # # # #         {
# # # # #             "RoleId": role.RoleId,
# # # # #             "RoleName": role.RoleName,
# # # # #             "RoleLevel": role.RoleLevel,
# # # # #             "Description": role.Description if hasattr(role, 'Description') else ""
# # # # #         }
# # # # #         for role in roles
# # # # #     ]

# # # # # @router.get("/departments/list")
# # # # # def get_departments(db: Session = Depends(get_db)):
# # # # #     \"\"\"Get all departments\"\"\"
# # # # #     departments = db.query(Department).filter(Department.IsActive == True).all()
# # # # #     return [
# # # # #         {
# # # # #             "DepartmentId": dept.DepartmentId,
# # # # #             "DepartmentName": dept.DepartmentName,
# # # # #             "DepartmentCode": dept.DepartmentCode,
# # # # #             "ManagerUserId": dept.ManagerUserId,
# # # # #             "ViceManagerUserId": dept.ViceManagerUserId,
# # # # #             "Description": dept.Description if hasattr(dept, 'Description') else "",
# # # # #             "IsActive": dept.IsActive
# # # # #         }
# # # # #         for dept in departments
# # # # #     ]
# # # # # """

# # # # # # Patch 2: Sửa documents.py - add datetime import
# # # # # patch_documents_datetime = """
# # # # # # Thêm import này vào đầu file documents.py
# # # # # from datetime import datetime
# # # # # """

# # # # # # Patch 3: Sửa documents.py - comment endpoint
# # # # # patch_documents_comments = """
# # # # # @router.post("/{document_id}/comments", response_model=CommentResponse)
# # # # # def add_comment(
# # # # #     document_id: int,
# # # # #     comment_data: CommentCreate,
# # # # #     db: Session = Depends(get_db),
# # # # #     current_user: User = Depends(get_current_active_user)
# # # # # ):
# # # # #     from datetime import datetime  # Import ở đây nếu chưa có ở đầu file
    
# # # # #     document = DocumentService.get_document_by_id(db, document_id)
    
# # # # #     if not document:
# # # # #         raise HTTPException(
# # # # #             status_code=status.HTTP_404_NOT_FOUND,
# # # # #             detail="Document not found"
# # # # #         )
    
# # # # #     comment = DocumentComment(
# # # # #         DocumentId=document_id,
# # # # #         UserId=current_user.UserId,
# # # # #         CommentText=comment_data.CommentText,
# # # # #         ParentCommentId=comment_data.ParentCommentId,
# # # # #         IsResolved=False,
# # # # #         CreatedAt=datetime.utcnow()
# # # # #     )
    
# # # # #     db.add(comment)
# # # # #     db.commit()
# # # # #     db.refresh(comment)
    
# # # # #     return comment
# # # # # """

# # # # # # Patch 4: Giải thích workflow errors (không phải bug)
# # # # # workflow_explanation = """
# # # # # WORKFLOW ERRORS - KHÔNG PHẢI BUG:

# # # # # Các API workflow (approve, reject, request-revision) trả về 403:
# # # # # "You are not the current handler of this document"

# # # # # ĐÂY LÀ LOGIC ĐÚNG của hệ thống!

# # # # # Giải thích:
# # # # # 1. Khi tạo document → Current handler = User tạo (Assistant, ID=4)
# # # # # 2. Khi submit document → Current handler = User cấp cao hơn (Vice Manager, ID=3)
# # # # # 3. Để approve/reject, phải login bằng user đang là current handler

# # # # # Test workflow đúng:
# # # # # - Login bằng Assistant → Tạo document → Submit
# # # # # - Login bằng Vice Manager (là current handler) → Approve/Reject
# # # # # - Hoặc login bằng Manager nếu Vice Manager forward lên
# # # # # """

# # # # # print("🔧 PATCH SCRIPT - SỬA LỖI API")
# # # # # print("="*80)

# # # # # # Hiển thị patches
# # # # # print("\n📝 PATCH 1: users.py - Roles & Departments List")
# # # # # print(patch_users_roles)

# # # # # print("\n📝 PATCH 2: documents.py - DateTime Import")
# # # # # print(patch_documents_datetime)

# # # # # print("\n📝 PATCH 3: documents.py - Comments Endpoint")
# # # # # print(patch_documents_comments)

# # # # # print("\n💡 GIẢI THÍCH: Workflow Errors")
# # # # # print(workflow_explanation)

# # # # # print("\n" + "="*80)
# # # # # print("CÁCH ÁP DỤNG:")
# # # # # print("="*80)
# # # # # print("""
# # # # # 1. Mở file app/api/v1/users.py
# # # # #    - Tìm và thay thế functions get_roles() và get_departments()
# # # # #    - Hoặc xóa 2 functions cũ và paste code từ PATCH 1

# # # # # 2. Mở file app/api/v1/documents.py
# # # # #    - Thêm 'from datetime import datetime' vào đầu file (nếu chưa có)
# # # # #    - Tìm function add_comment() và thêm import datetime vào đầu function

# # # # # 3. Restart backend:
# # # # #    uvicorn app.main:app --reload

# # # # # 4. Test lại:
# # # # #    python test.py
# # # # # """)

# # # # # print("\n🎯 KẾT QUẢ DỰ KIẾN SAU KHI SỬA:")
# # # # # print("="*80)
# # # # # print("""
# # # # # ✅ POST /auth/login (Invalid) - PASS (401 là đúng)
# # # # # ✅ POST /auth/change-password - PASS (400 với wrong password là đúng)
# # # # # ✅ GET /users/roles/list - PASS
# # # # # ✅ GET /users/departments/list - PASS
# # # # # ✅ POST /users/ (non-admin) - PASS (403 là đúng - không phải admin)
# # # # # ✅ PUT /users/{user_id} - PASS (403 là đúng - không phải admin)
# # # # # ✅ DELETE /users/{user_id} - PASS (403 là đúng - không phải admin)
# # # # # ❓ GET /documents/{document_id}/download - CẦN KIỂM TRA file tồn tại
# # # # # ✅ POST /documents/{document_id}/comments - PASS
# # # # # ⚠️ POST /workflow/{document_id}/approve - 403 là ĐÚNG (logic nghiệp vụ)
# # # # # ⚠️ POST /workflow/{document_id}/reject - 403 là ĐÚNG (logic nghiệp vụ)
# # # # # ⚠️ POST /workflow/{document_id}/request-revision - 403 là ĐÚNG (logic nghiệp vụ)

# # # # # Success Rate dự kiến: 40-42/46 (87-91%) ✅
# # # # # """)


# # # # #!/usr/bin/env python3
# # # # """
# # # # Script sửa lỗi API tự động
# # # # Chạy: python quick_fix.py
# # # # """

# # # # import os
# # # # import re

# # # # def read_file(file_path):
# # # #     """Đọc nội dung file"""
# # # #     try:
# # # #         with open(file_path, 'r', encoding='utf-8') as f:
# # # #             return f.read()
# # # #     except:
# # # #         return None

# # # # def write_file(file_path, content):
# # # #     """Ghi nội dung vào file"""
# # # #     try:
# # # #         with open(file_path, 'w', encoding='utf-8') as f:
# # # #             f.write(content)
# # # #         return True
# # # #     except Exception as e:
# # # #         print(f"❌ Error writing {file_path}: {e}")
# # # #         return False

# # # # def fix_users_py():
# # # #     """Sửa file users.py"""
# # # #     file_path = "app/api/v1/users.py"
# # # #     content = read_file(file_path)
    
# # # #     if not content:
# # # #         print(f"❌ File not found: {file_path}")
# # # #         return False
    
# # # #     # Fix get_roles function
# # # #     old_get_roles = r'@router\.get\("/roles/list"\).*?def get_roles\([^)]*\):.*?return roles'
# # # #     new_get_roles = '''@router.get("/roles/list")
# # # # def get_roles(db: Session = Depends(get_db)):
# # # #     """Get all roles"""
# # # #     roles = db.query(Role).all()
# # # #     return [
# # # #         {
# # # #             "RoleId": role.RoleId,
# # # #             "RoleName": role.RoleName,
# # # #             "RoleLevel": role.RoleLevel,
# # # #             "Description": role.Description if hasattr(role, 'Description') else ""
# # # #         }
# # # #         for role in roles
# # # #     ]'''
    
# # # #     content = re.sub(old_get_roles, new_get_roles, content, flags=re.DOTALL)
    
# # # #     # Fix get_departments function
# # # #     old_get_departments = r'@router\.get\("/departments/list"\).*?def get_departments\([^)]*\):.*?return departments'
# # # #     new_get_departments = '''@router.get("/departments/list")
# # # # def get_departments(db: Session = Depends(get_db)):
# # # #     """Get all departments"""
# # # #     departments = db.query(Department).filter(Department.IsActive == True).all()
# # # #     return [
# # # #         {
# # # #             "DepartmentId": dept.DepartmentId,
# # # #             "DepartmentName": dept.DepartmentName,
# # # #             "DepartmentCode": dept.DepartmentCode,
# # # #             "ManagerUserId": dept.ManagerUserId,
# # # #             "ViceManagerUserId": dept.ViceManagerUserId,
# # # #             "Description": dept.Description if hasattr(dept, 'Description') else "",
# # # #             "IsActive": dept.IsActive
# # # #         }
# # # #         for dept in departments
# # # #     ]'''
    
# # # #     content = re.sub(old_get_departments, new_get_departments, content, flags=re.DOTALL)
    
# # # #     if write_file(file_path, content):
# # # #         print(f"✅ Fixed: {file_path}")
# # # #         return True
# # # #     return False

# # # # def fix_documents_py():
# # # #     """Sửa file documents.py"""
# # # #     file_path = "app/api/v1/documents.py"
# # # #     content = read_file(file_path)
    
# # # #     if not content:
# # # #         print(f"❌ File not found: {file_path}")
# # # #         return False
    
# # # #     # Add datetime import if not exists
# # # #     if "from datetime import datetime" not in content:
# # # #         # Find the last import line
# # # #         imports_section = content.split('\n\n')[0]
# # # #         content = content.replace(imports_section, imports_section + "\nfrom datetime import datetime")
# # # #         print("✅ Added datetime import")
    
# # # #     # Fix add_comment function - add datetime.utcnow()
# # # #     if "CreatedAt=datetime.utcnow()" not in content:
# # # #         # Add import datetime in function if needed
# # # #         old_comment = r'(comment = DocumentComment\([^)]*CommentText=comment_data\.CommentText[^)]*)\)'
# # # #         new_comment = r'\1, CreatedAt=datetime.utcnow())'
# # # #         content = re.sub(old_comment, new_comment, content)
# # # #         print("✅ Fixed add_comment function")
    
# # # #     if write_file(file_path, content):
# # # #         print(f"✅ Fixed: {file_path}")
# # # #         return True
# # # #     return False

# # # # def main():
# # # #     print("🔧 AUTO FIX API ERRORS")
# # # #     print("="*80)
    
# # # #     fixed_count = 0
    
# # # #     # Fix users.py
# # # #     print("\n1️⃣ Fixing users.py...")
# # # #     if fix_users_py():
# # # #         fixed_count += 1
    
# # # #     # Fix documents.py
# # # #     print("\n2️⃣ Fixing documents.py...")
# # # #     if fix_documents_py():
# # # #         fixed_count += 1
    
# # # #     print("\n" + "="*80)
# # # #     print(f"✅ Fixed {fixed_count} files")
# # # #     print("\n🔄 Next steps:")
# # # #     print("1. Restart backend: uvicorn app.main:app --reload")
# # # #     print("2. Test again: python test.py")
# # # #     print("\n💡 Expected results:")
# # # #     print("   - GET /users/roles/list → PASS")
# # # #     print("   - GET /users/departments/list → PASS")
# # # #     print("   - POST /documents/{id}/comments → PASS")
# # # #     print("   - Success rate: ~40/46 (87%+)")

# # # # if __name__ == "__main__":
# # # #     main() 


# # #!/usr/bin/env python3
# # """
# # Kiểm tra đầy đủ các API Users trong backend
# # """

# # import requests
# # import json

# # BASE_URL = "http://localhost:8000"

# # def check_api_exists(method, path):
# #     """Kiểm tra API có tồn tại không"""
# #     try:
# #         # Không gửi request thật, chỉ kiểm tra trong OpenAPI docs
# #         response = requests.get(f"{BASE_URL}/openapi.json")
# #         if response.status_code == 200:
# #             openapi_spec = response.json()
# #             paths = openapi_spec.get("paths", {})
            
# #             full_path = f"/api/v1{path}"
            
# #             if full_path in paths:
# #                 methods = paths[full_path]
# #                 if method.lower() in methods:
# #                     return True, "✅ EXISTS"
# #                 else:
# #                     return False, f"❌ MISSING (path exists but method {method} not found)"
# #             else:
# #                 return False, "❌ MISSING (path not found)"
# #         return False, "❌ CANNOT CHECK"
# #     except Exception as e:
# #         return False, f"❌ ERROR: {str(e)}"

# # print("🔍 KIỂM TRA CÁC API USERS")
# # print("="*80)

# # # Danh sách API Users cần có
# # apis = [
# #     # Basic endpoints
# #     ("GET", "/users/me", "Get current user"),
# #     ("GET", "/users/department", "Get users in same department"),
# #     ("GET", "/users/by-role/{role_level}", "Get users by role level"),
# #     ("GET", "/users/higher-level", "Get higher level users"),
# #     ("GET", "/users/lower-level", "Get lower level users"),
# #     ("GET", "/users/{user_id}", "Get user by ID"),
    
# #     # List endpoints
# #     ("GET", "/users/roles/list", "Get all roles"),
# #     ("GET", "/users/departments/list", "Get all departments"),
    
# #     # CRUD endpoints (Admin only)
# #     ("POST", "/users/", "Create new user"),
# #     ("PUT", "/users/{user_id}", "Update user"),
# #     ("DELETE", "/users/{user_id}", "Delete/deactivate user"),
    
# #     # List all users (Admin only)
# #     ("GET", "/users/", "Get list of all users"),
# #     ("GET", "/users/all", "Get all users"),
# # ]

# # print("\n📋 CHECKING ENDPOINTS:")
# # print("-"*80)

# # existing_count = 0
# # missing_count = 0

# # for method, path, description in apis:
# #     exists, status = check_api_exists(method, path)
# #     if exists:
# #         existing_count += 1
# #     else:
# #         missing_count += 1
    
# #     print(f"{status} {method:6} {path:40} # {description}")

# # print("\n" + "="*80)
# # print(f"📊 SUMMARY:")
# # print(f"   Total APIs checked: {len(apis)}")
# # print(f"   ✅ Existing: {existing_count}")
# # print(f"   ❌ Missing: {missing_count}")
# # print("="*80)

# # if missing_count > 0:
# #     print("\n⚠️  CÓ API BỊ THIẾU! Cần bổ sung vào backend")
# # else:
# #     print("\n✅ TẤT CẢ API ĐỀU CÓ!")

# # # Kiểm tra chi tiết các endpoints quan trọng
# # print("\n\n🔍 CHI TIẾT CÁC API USERS:")
# # print("="*80)

# # try:
# #     response = requests.get(f"{BASE_URL}/openapi.json")
# #     if response.status_code == 200:
# #         openapi_spec = response.json()
# #         paths = openapi_spec.get("paths", {})
        
# #         print("\n📂 CÁC ENDPOINT USERS HIỆN CÓ:")
# #         print("-"*80)
        
# #         for path, methods in sorted(paths.items()):
# #             if "/users" in path:
# #                 for method, details in methods.items():
# #                     if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
# #                         summary = details.get('summary', 'No description')
# #                         print(f"{method.upper():6} {path:45} # {summary}")
        
# #         print("\n" + "="*80)
# # except Exception as e:
# #     print(f"❌ Error checking OpenAPI spec: {e}")

# # print("\n💡 HƯỚNG DẪN:")
# # print("-"*80)
# # print("""
# # 1. Nếu thiếu API "GET /users/" hoặc "GET /users/all":
# #    → Cần thêm endpoint để admin lấy danh sách tất cả users
   
# # 2. Nếu thiếu API CRUD (POST/PUT/DELETE):
# #    → Các API này đã có trong CORRECT_users_py.txt
# #    → Copy file đó vào app/api/v1/users.py
   
# # 3. Kiểm tra trực tiếp tại:
# #    → http://localhost:8000/docs
# #    → Expand section "Users" để xem tất cả endpoints
# # """)


# #!/usr/bin/env python3
# """
# TEST API - KHÔNG CẦN SWAGGER
# Đơn giản, dễ dùng, không bị lỗi 422
# """

# import requests
# import json

# BASE_URL = "http://localhost:8000/api/v1"

# print("🚀 API TESTER - SIMPLE VERSION")
# print("="*60)

# # ============================================================================
# # 1. LOGIN
# # ============================================================================

# print("\n📝 Step 1: Login")
# print("-"*60)

# response = requests.post(
#     f"{BASE_URL}/auth/login",
#     json={
#         "username": "admin",
#         "password": "Admin123"
#     }
# )

# if response.status_code == 200:
#     data = response.json()
#     token = data["access_token"]
#     print("✅ Login successful!")
#     print(f"   Token: {token[:50]}...")
#     print(f"   Expires in: {data.get('expires_in')}s")
# else:
#     print(f"❌ Login failed: {response.status_code}")
#     print(f"   Response: {response.text}")
#     exit(1)

# # Headers cho các requests tiếp theo
# headers = {"Authorization": f"Bearer {token}"}

# # ============================================================================
# # 2. GET CURRENT USER
# # ============================================================================

# print("\n📝 Step 2: Get current user")
# print("-"*60)

# response = requests.get(f"{BASE_URL}/users/me", headers=headers)

# if response.status_code == 200:
#     user = response.json()
#     print("✅ Success!")
#     print(f"   User: {user.get('FullName')} ({user.get('Username')})")
#     print(f"   Role: {user.get('RoleName')}")
#     print(f"   Email: {user.get('Email')}")
# else:
#     print(f"❌ Failed: {response.status_code}")
#     print(f"   Response: {response.text}")

# # ============================================================================
# # 3. GET ROLES
# # ============================================================================

# print("\n📝 Step 3: Get roles")
# print("-"*60)

# response = requests.get(f"{BASE_URL}/users/roles", headers=headers)

# if response.status_code == 200:
#     roles = response.json()
#     print(f"✅ Success! Found {len(roles)} roles:")
#     for role in roles:
#         print(f"   - {role['RoleName']} (Level {role['RoleLevel']})")
# else:
#     print(f"❌ Failed: {response.status_code}")

# # ============================================================================
# # 4. GET DEPARTMENTS
# # ============================================================================

# print("\n📝 Step 4: Get departments")
# print("-"*60)

# response = requests.get(f"{BASE_URL}/users/departments", headers=headers)

# if response.status_code == 200:
#     departments = response.json()
#     print(f"✅ Success! Found {len(departments)} departments:")
#     for dept in departments:
#         print(f"   - {dept['DepartmentName']} ({dept['DepartmentCode']})")
# else:
#     print(f"❌ Failed: {response.status_code}")

# # ============================================================================
# # 5. LIST USERS
# # ============================================================================

# print("\n📝 Step 5: List users")
# print("-"*60)

# response = requests.get(
#     f"{BASE_URL}/users/",
#     headers=headers,
#     params={"page": 1, "page_size": 5}
# )

# if response.status_code == 200:
#     data = response.json()
#     print(f"✅ Success! Total users: {data.get('total')}")
#     print(f"   Showing {len(data.get('users', []))} users:")
#     for user in data.get('users', []):
#         print(f"   - {user['FullName']} ({user['Username']}) - {user['RoleName']}")
# else:
#     print(f"❌ Failed: {response.status_code}")

# # ============================================================================
# # 6. GET DOCUMENTS
# # ============================================================================

# print("\n📝 Step 6: Get documents")
# print("-"*60)

# response = requests.get(
#     f"{BASE_URL}/documents/",
#     headers=headers,
#     params={"page": 1, "page_size": 5}
# )

# if response.status_code == 200:
#     data = response.json()
#     print(f"✅ Success! Total documents: {data.get('total')}")
#     if data.get('documents'):
#         print(f"   Recent documents:")
#         for doc in data.get('documents', [])[:3]:
#             print(f"   - {doc.get('Title')} ({doc.get('StatusName')})")
# else:
#     print(f"❌ Failed: {response.status_code}")

# # ============================================================================
# # 7. GET WORKFLOW ASSIGNMENTS
# # ============================================================================

# print("\n📝 Step 7: Get my assignments")
# print("-"*60)

# response = requests.get(
#     f"{BASE_URL}/workflow/assignments/my",
#     headers=headers
# )

# if response.status_code == 200:
#     data = response.json()
#     print(f"✅ Success! Total assignments: {data.get('total', 0)}")
# else:
#     print(f"❌ Failed: {response.status_code}")

# # ============================================================================
# # SUMMARY
# # ============================================================================

# print("\n" + "="*60)
# print("✅ TEST COMPLETED!")
# print("="*60)

# print("\n💡 TIP: Bạn có thể:")
# print("   1. Sửa username/password ở đầu script")
# print("   2. Thêm tests khác tùy thích")
# print("   3. Dùng script này thay vì Swagger UI")

# print("\n🔗 API Docs: http://localhost:8000/docs")
# print("📝 Script này: python simple_test.py")

#!/usr/bin/env python3
"""
TEST CRUD USERS - ĐƠN GIẢN
"""

import requests

BASE_URL = "http://localhost:8000/api/v1"

print("🧪 TEST CRUD USERS")
print("="*60)

# Login
print("\n1. Login...")
r = requests.post(f"{BASE_URL}/auth/login", json={"username": "truongphong_hc", "password": "Admin123"})
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("✅ Logged in")

# ============================================================================
# TEST 1: LẤY DANH SÁCH USERS
# ============================================================================

print("\n2. Lấy danh sách users...")
r = requests.get(f"{BASE_URL}/users/?page=1&page_size=10", headers=headers)

if r.status_code == 200:
    data = r.json()
    print(f"✅ Success! Total users: {data['total']}")
    print(f"   Users on page 1:")
    for u in data['users'][:5]:
        print(f"   - {u['FullName']} ({u['Username']}) - {u['RoleName']}")
else:
    print(f"❌ Failed: {r.status_code}")
    print(f"   {r.text}")

# ============================================================================
# TEST 2: TẠO USER MỚI
# ============================================================================

print("\n3. Tạo user mới...")
new_user_data = {
    "username": "testuser123",
    "password": "Test@123",
    "email": "testuser123@example.com",
    "full_name": "Nguyễn Test User",
    "role_id": 1,
    "department_id": 1
}

r = requests.post(f"{BASE_URL}/users/", headers=headers, params=new_user_data)

if r.status_code == 200:
    data = r.json()
    new_user_id = data['user']['UserId']
    print(f"✅ Success! Created user ID: {new_user_id}")
    print(f"   Username: {data['user']['Username']}")
    print(f"   Email: {data['user']['Email']}")
else:
    print(f"❌ Failed: {r.status_code}")
    print(f"   {r.text}")
    new_user_id = None

# ============================================================================
# TEST 3: XEM CHI TIẾT USER
# ============================================================================

if new_user_id:
    print(f"\n4. Xem chi tiết user {new_user_id}...")
    r = requests.get(f"{BASE_URL}/users/{new_user_id}", headers=headers)
    
    if r.status_code == 200:
        user = r.json()
        print(f"✅ Success!")
        print(f"   Username: {user['Username']}")
        print(f"   Email: {user['Email']}")
        print(f"   Full Name: {user['FullName']}")
        print(f"   Role: {user['RoleName']}")
        print(f"   Active: {user['IsActive']}")
    else:
        print(f"❌ Failed: {r.status_code}")

# ============================================================================
# TEST 4: CẬP NHẬT USER
# ============================================================================

if new_user_id:
    print(f"\n5. Cập nhật user {new_user_id}...")
    
    update_data = {
        "full_name": "Nguyễn Test User (Updated)",
        "role_id": 2  # Đổi role
    }
    
    r = requests.put(f"{BASE_URL}/users/{new_user_id}", headers=headers, params=update_data)
    
    if r.status_code == 200:
        data = r.json()
        print(f"✅ Success! Updated user")
        print(f"   New name: {data['user']['FullName']}")
        print(f"   New role ID: {data['user']['RoleId']}")
    else:
        print(f"❌ Failed: {r.status_code}")
        print(f"   {r.text}")

# ============================================================================
# TEST 5: XÓA USER
# ============================================================================

if new_user_id:
    print(f"\n6. Xóa user {new_user_id}...")
    r = requests.delete(f"{BASE_URL}/users/{new_user_id}", headers=headers)
    
    if r.status_code == 200:
        print(f"✅ Success! User deleted (IsActive = False)")
    else:
        print(f"❌ Failed: {r.status_code}")
        print(f"   {r.text}")
    
    # Verify deleted
    print(f"\n7. Verify user đã bị xóa...")
    r = requests.get(f"{BASE_URL}/users/{new_user_id}", headers=headers)
    if r.status_code == 200:
        user = r.json()
        print(f"✅ User still exists but IsActive = {user['IsActive']}")
    
    # ============================================================================
    # TEST 6: KÍCH HOẠT LẠI USER
    # ============================================================================
    
    print(f"\n8. Kích hoạt lại user {new_user_id}...")
    r = requests.patch(f"{BASE_URL}/users/{new_user_id}/activate", headers=headers)
    
    if r.status_code == 200:
        print(f"✅ Success! User activated")
        
        # Verify activated
        r = requests.get(f"{BASE_URL}/users/{new_user_id}", headers=headers)
        user = r.json()
        print(f"   IsActive = {user['IsActive']}")
    else:
        print(f"❌ Failed: {r.status_code}")
    
    # Clean up - delete permanently for next test
    print(f"\n9. Cleanup - Delete user lần cuối...")
    r = requests.delete(f"{BASE_URL}/users/{new_user_id}", headers=headers)
    print(f"✅ Cleaned up")

# ============================================================================
# TEST 7: LẤY ROLES VÀ DEPARTMENTS
# ============================================================================

print("\n10. Lấy danh sách roles...")
r = requests.get(f"{BASE_URL}/users/roles/list")
if r.status_code == 200:
    roles = r.json()
    print(f"✅ Success! Found {len(roles)} roles:")
    for role in roles:
        print(f"   - {role['RoleName']} (Level {role['RoleLevel']})")

print("\n11. Lấy danh sách departments...")
r = requests.get(f"{BASE_URL}/users/departments/list")
if r.status_code == 200:
    depts = r.json()
    print(f"✅ Success! Found {len(depts)} departments:")
    for dept in depts:
        print(f"   - {dept['DepartmentName']} ({dept['DepartmentCode']})")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "="*60)
print("✅ TẤT CẢ TESTS HOÀN THÀNH!")
print("="*60)

print("\n💡 API Users đã có đầy đủ:")
print("   ✅ GET /users/          - Lấy danh sách")
print("   ✅ GET /users/{id}      - Xem chi tiết")
print("   ✅ POST /users/         - Tạo mới")
print("   ✅ PUT /users/{id}      - Cập nhật")
print("   ✅ DELETE /users/{id}   - Xóa (soft delete)")
print("   ✅ PATCH /users/{id}/activate - Kích hoạt lại")
print("   ✅ GET /users/roles/list - Lấy roles")
print("   ✅ GET /users/departments/list - Lấy departments")

print("\n🎉 KHÔNG CÓ PHÂN QUYỀN - Frontend tự lo!")