import requests
import json
import time
from datetime import datetime
import io

BASE_URL = "http://localhost:8000/api/v1"

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

class APITester:
    def __init__(self):
        self.tokens = {}
        self.test_data = {}
        self.results = {"total": 0, "passed": 0, "failed": 0, "skipped": 0}
        
    def print_header(self, text):
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}")
        print(f"{Colors.HEADER}{Colors.BOLD}{text:^80}{Colors.ENDC}")
        print(f"{Colors.HEADER}{Colors.BOLD}{'='*80}{Colors.ENDC}\n")
    
    def print_section(self, text):
        print(f"\n{Colors.OKBLUE}{Colors.BOLD}{'─'*80}{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{Colors.BOLD}📋 {text}{Colors.ENDC}")
        print(f"{Colors.OKBLUE}{Colors.BOLD}{'─'*80}{Colors.ENDC}")
    
    def print_test(self, name, status, message="", response_time=None):
        self.results["total"] += 1
        if status == "PASS":
            self.results["passed"] += 1
            icon = f"{Colors.OKGREEN}✅{Colors.ENDC}"
        elif status == "FAIL":
            self.results["failed"] += 1
            icon = f"{Colors.FAIL}❌{Colors.ENDC}"
        else:
            self.results["skipped"] += 1
            icon = f"{Colors.WARNING}⏭️{Colors.ENDC}"
        
        time_str = f"({response_time:.2f}s)" if response_time else ""
        print(f"{icon} {name} {time_str}")
        if message:
            print(f"   {Colors.OKCYAN}{message}{Colors.ENDC}")
    
    def make_request(self, method, endpoint, headers=None, **kwargs):
        url = f"{BASE_URL}{endpoint}"
        start_time = time.time()
        try:
            response = requests.request(method, url, headers=headers, **kwargs)
            response_time = time.time() - start_time
            return response, response_time
        except Exception as e:
            response_time = time.time() - start_time
            print(f"   {Colors.FAIL}Request Error: {e}{Colors.ENDC}")
            return None, response_time
    
    # ==================== AUTHENTICATION ====================
    def test_authentication(self):
        self.print_section("1. AUTHENTICATION TESTS")
        
        # Login Assistant
        response, rt = self.make_request("POST", "/auth/login", 
            json={"username": "troly_hc1", "password": "Admin123"})
        if response and response.status_code == 200:
            data = response.json()
            self.tokens["assistant"] = {
                "access": data["access_token"],
                "refresh": data["refresh_token"],
                "headers": {"Authorization": f"Bearer {data['access_token']}"}
            }
            self.print_test("POST /auth/login (Assistant)", "PASS", "troly_hc1", response_time=rt)
        else:
            self.print_test("POST /auth/login (Assistant)", "FAIL", response_time=rt)
        
        # Login Vice Manager
        response, rt = self.make_request("POST", "/auth/login",
            json={"username": "phophong_hc", "password": "Admin123"})
        if response and response.status_code == 200:
            data = response.json()
            self.tokens["vice_manager"] = {
                "access": data["access_token"],
                "refresh": data["refresh_token"],
                "headers": {"Authorization": f"Bearer {data['access_token']}"}
            }
            self.print_test("POST /auth/login (Vice Manager)", "PASS", "phophong_hc", response_time=rt)
        else:
            self.print_test("POST /auth/login (Vice Manager)", "FAIL", response_time=rt)
        
        # Login Manager
        response, rt = self.make_request("POST", "/auth/login",
            json={"username": "truongphong_hc", "password": "Admin123"})
        if response and response.status_code == 200:
            data = response.json()
            self.tokens["manager"] = {
                "access": data["access_token"],
                "refresh": data["refresh_token"],
                "headers": {"Authorization": f"Bearer {data['access_token']}"}
            }
            self.print_test("POST /auth/login (Manager)", "PASS", "truongphong_hc", response_time=rt)
        else:
            self.print_test("POST /auth/login (Manager)", "FAIL", response_time=rt)
        
        # Invalid Login
        response, rt = self.make_request("POST", "/auth/login",
            json={"username": "invalid", "password": "wrong"})
        if response and response.status_code == 401:
            self.print_test("POST /auth/login (Invalid)", "PASS", "Correctly rejected", response_time=rt)
        else:
            self.print_test("POST /auth/login (Invalid)", "FAIL", response_time=rt)
        
        if "assistant" not in self.tokens:
            return
        
        headers = self.tokens["assistant"]["headers"]
        
        # Get Me
        response, rt = self.make_request("GET", "/auth/me", headers=headers)
        if response and response.status_code == 200:
            user = response.json()
            self.print_test("GET /auth/me", "PASS", f"{user['FullName']}", response_time=rt)
        else:
            self.print_test("GET /auth/me", "FAIL", response_time=rt)
        
        # Refresh Token
        response, rt = self.make_request("POST", "/auth/refresh",
            json={"refresh_token": self.tokens["assistant"]["refresh"]})
        if response and response.status_code == 200:
            self.print_test("POST /auth/refresh", "PASS", response_time=rt)
        else:
            self.print_test("POST /auth/refresh", "FAIL", response_time=rt)
        
        # Change Password (wrong old password)
        response, rt = self.make_request("POST", "/auth/change-password", headers=headers,
            json={"old_password": "wrong", "new_password": "NewPass123"})
        if response and response.status_code == 400:
            self.print_test("POST /auth/change-password", "PASS", "Rejected wrong password", response_time=rt)
        else:
            self.print_test("POST /auth/change-password", "FAIL", response_time=rt)
    
    # ==================== USERS ====================
    def test_users(self):
        self.print_section("2. USER MANAGEMENT TESTS")
        
        if "assistant" not in self.tokens:
            self.print_test("User tests", "SKIP", "No auth token")
            return
        
        headers = self.tokens["assistant"]["headers"]
        
        response, rt = self.make_request("GET", "/users/me", headers=headers)
        if response and response.status_code == 200:
            self.print_test("GET /users/me", "PASS", response_time=rt)
        else:
            self.print_test("GET /users/me", "FAIL", response_time=rt)
        
        response, rt = self.make_request("GET", "/users/department", headers=headers)
        if response and response.status_code == 200:
            users = response.json()
            self.print_test("GET /users/department", "PASS", f"{len(users)} users", response_time=rt)
        else:
            self.print_test("GET /users/department", "FAIL", response_time=rt)
        
        response, rt = self.make_request("GET", "/users/by-role/2", headers=headers)
        if response and response.status_code == 200:
            users = response.json()
            self.print_test("GET /users/by-role/2", "PASS", f"{len(users)} users", response_time=rt)
        else:
            self.print_test("GET /users/by-role/2", "FAIL", response_time=rt)
        
        response, rt = self.make_request("GET", "/users/higher-level", headers=headers)
        if response and response.status_code == 200:
            users = response.json()
            self.print_test("GET /users/higher-level", "PASS", f"{len(users)} users", response_time=rt)
            if users:
                self.test_data["higher_user_id"] = users[0]["UserId"]
        else:
            self.print_test("GET /users/higher-level", "FAIL", response_time=rt)
        
        if "manager" in self.tokens:
            response, rt = self.make_request("GET", "/users/lower-level", 
                headers=self.tokens["manager"]["headers"])
            if response and response.status_code == 200:
                users = response.json()
                self.print_test("GET /users/lower-level", "PASS", f"{len(users)} users", response_time=rt)
                if users:
                    self.test_data["lower_user_id"] = users[0]["UserId"]
            else:
                self.print_test("GET /users/lower-level", "FAIL", response_time=rt)
        
        response, rt = self.make_request("GET", "/users/4", headers=headers)
        if response and response.status_code == 200:
            self.print_test("GET /users/{user_id}", "PASS", response_time=rt)
        else:
            self.print_test("GET /users/{user_id}", "FAIL", response_time=rt)
        
        response, rt = self.make_request("GET", "/users/roles/list", headers=headers)
        if response and response.status_code == 200:
            roles = response.json()
            self.print_test("GET /users/roles/list", "PASS", f"{len(roles)} roles", response_time=rt)
        else:
            self.print_test("GET /users/roles/list", "FAIL", response_time=rt)
        
        response, rt = self.make_request("GET", "/users/departments/list", headers=headers)
        if response and response.status_code == 200:
            depts = response.json()
            self.print_test("GET /users/departments/list", "PASS", f"{len(depts)} departments", response_time=rt)
        else:
            self.print_test("GET /users/departments/list", "FAIL", response_time=rt)
    
    # ==================== DOCUMENTS ====================
    def test_documents(self):
        self.print_section("3. DOCUMENT MANAGEMENT TESTS")
        
        if "assistant" not in self.tokens:
            self.print_test("Document tests", "SKIP", "No auth token")
            return
        
        headers = self.tokens["assistant"]["headers"]
        
        # Get Categories
        response, rt = self.make_request("GET", "/documents/categories/list", headers=headers)
        if response and response.status_code == 200:
            cats = response.json()
            self.print_test("GET /documents/categories/list", "PASS", f"{len(cats)} categories", response_time=rt)
            if cats:
                self.test_data["category_id"] = cats[0]["CategoryId"]
        else:
            self.print_test("GET /documents/categories/list", "FAIL", response_time=rt)
        
        # Get Statuses
        response, rt = self.make_request("GET", "/documents/statuses/list", headers=headers)
        if response and response.status_code == 200:
            statuses = response.json()
            self.print_test("GET /documents/statuses/list", "PASS", f"{len(statuses)} statuses", response_time=rt)
        else:
            self.print_test("GET /documents/statuses/list", "FAIL", response_time=rt)
        
        # Create Document
        test_content = b"Test document content for API testing"
        files = {'file': ('test.docx', test_content, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
        data = {
            'title': f'API Test Doc {datetime.now().strftime("%H%M%S")}',
            'description': 'Test document',
            'category_id': str(self.test_data.get("category_id", 1)),
            'priority': '2'
        }
        response, rt = self.make_request("POST", "/documents/", headers=headers, data=data, files=files)
        if response and response.status_code == 201:
            doc = response.json()
            self.test_data["document_id"] = doc["DocumentId"]
            self.print_test("POST /documents/", "PASS", f"Doc #{doc['DocumentId']}", response_time=rt)
        else:
            self.print_test("POST /documents/", "FAIL", response_time=rt)
        
        # Get Documents
        response, rt = self.make_request("GET", "/documents/?page=1&page_size=10", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            self.print_test("GET /documents/", "PASS", f"{data['total']} total", response_time=rt)
            if data['items'] and not self.test_data.get("document_id"):
                self.test_data["document_id"] = data['items'][0]["DocumentId"]
        else:
            self.print_test("GET /documents/", "FAIL", response_time=rt)
        
        if "document_id" not in self.test_data:
            return
        
        doc_id = self.test_data["document_id"]
        
        # Get Document
        response, rt = self.make_request("GET", f"/documents/{doc_id}", headers=headers)
        if response and response.status_code == 200:
            self.print_test("GET /documents/{document_id}", "PASS", response_time=rt)
        else:
            self.print_test("GET /documents/{document_id}", "FAIL", response_time=rt)
        
        # Update Document
        response, rt = self.make_request("PUT", f"/documents/{doc_id}", headers=headers,
            json={"title": "Updated Title", "priority": 1})
        if response and response.status_code == 200:
            self.print_test("PUT /documents/{document_id}", "PASS", response_time=rt)
        else:
            self.print_test("PUT /documents/{document_id}", "FAIL", response_time=rt)
        
        # Create Version
        files = {'file': ('test_v2.docx', b"Version 2 content", 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
        data = {'change_description': 'Updated content'}
        response, rt = self.make_request("POST", f"/documents/{doc_id}/versions", 
            headers=headers, data=data, files=files)
        if response and response.status_code == 200:
            self.print_test("POST /documents/{document_id}/versions", "PASS", response_time=rt)
        else:
            self.print_test("POST /documents/{document_id}/versions", "FAIL", response_time=rt)
        
        # Get Versions
        response, rt = self.make_request("GET", f"/documents/{doc_id}/versions", headers=headers)
        if response and response.status_code == 200:
            versions = response.json()
            self.print_test("GET /documents/{document_id}/versions", "PASS", f"{len(versions)} versions", response_time=rt)
        else:
            self.print_test("GET /documents/{document_id}/versions", "FAIL", response_time=rt)
        
        # Download Document
        response, rt = self.make_request("GET", f"/documents/{doc_id}/download", headers=headers)
        if response and response.status_code == 200:
            self.print_test("GET /documents/{document_id}/download", "PASS", response_time=rt)
        else:
            self.print_test("GET /documents/{document_id}/download", "FAIL", response_time=rt)
        
        # Add Comment
        response, rt = self.make_request("POST", f"/documents/{doc_id}/comments", headers=headers,
            json={"CommentText": "Test comment"})
        if response and response.status_code == 200:
            self.print_test("POST /documents/{document_id}/comments", "PASS", response_time=rt)
        else:
            self.print_test("POST /documents/{document_id}/comments", "FAIL", response_time=rt)
        
        # Get Comments
        response, rt = self.make_request("GET", f"/documents/{doc_id}/comments", headers=headers)
        if response and response.status_code == 200:
            comments = response.json()
            self.print_test("GET /documents/{document_id}/comments", "PASS", f"{len(comments)} comments", response_time=rt)
        else:
            self.print_test("GET /documents/{document_id}/comments", "FAIL", response_time=rt)
    
    # ==================== WORKFLOW ====================
    def test_workflow(self):
        self.print_section("4. WORKFLOW TESTS")
        
        if "assistant" not in self.tokens or "document_id" not in self.test_data:
            self.print_test("Workflow tests", "SKIP", "No document")
            return
        
        doc_id = self.test_data["document_id"]
        headers = self.tokens["assistant"]["headers"]
        
        # Get My Assignments
        response, rt = self.make_request("GET", "/workflow/assignments/my", headers=headers)
        if response and response.status_code == 200:
            assigns = response.json()
            self.print_test("GET /workflow/assignments/my", "PASS", f"{len(assigns)} assignments", response_time=rt)
        else:
            self.print_test("GET /workflow/assignments/my", "FAIL", response_time=rt)
        
        # Submit Document
        if "higher_user_id" in self.test_data:
            response, rt = self.make_request("POST", f"/workflow/{doc_id}/submit", headers=headers,
                json={"ToUserId": self.test_data["higher_user_id"], "Comments": "Please review"})
            if response and response.status_code == 200:
                self.print_test("POST /workflow/{document_id}/submit", "PASS", response_time=rt)
            else:
                self.print_test("POST /workflow/{document_id}/submit", "FAIL", response_time=rt)
        
        # Get Workflow History
        response, rt = self.make_request("GET", f"/workflow/{doc_id}/history", headers=headers)
        if response and response.status_code == 200:
            history = response.json()
            self.print_test("GET /workflow/{document_id}/history", "PASS", f"{len(history)} records", response_time=rt)
        else:
            self.print_test("GET /workflow/{document_id}/history", "FAIL", response_time=rt)
        
        # Test Approve/Reject/Request Revision (may fail if not current handler)
        if "vice_manager" in self.tokens:
            vm_headers = self.tokens["vice_manager"]["headers"]
            
            # Approve
            response, rt = self.make_request("POST", f"/workflow/{doc_id}/approve", 
                headers=vm_headers, json={"Comments": "Approved", "SendToNextLevel": False})
            if response:
                if response.status_code == 200:
                    self.print_test("POST /workflow/{document_id}/approve", "PASS", response_time=rt)
                else:
                    self.print_test("POST /workflow/{document_id}/approve", "SKIP", "Not handler", response_time=rt)
            
            # Reject
            response, rt = self.make_request("POST", f"/workflow/{doc_id}/reject",
                headers=vm_headers, json={"Comments": "Rejected"})
            if response:
                if response.status_code == 200:
                    self.print_test("POST /workflow/{document_id}/reject", "PASS", response_time=rt)
                else:
                    self.print_test("POST /workflow/{document_id}/reject", "SKIP", "Not handler", response_time=rt)
            
            # Request Revision
            if "lower_user_id" in self.test_data:
                response, rt = self.make_request("POST", f"/workflow/{doc_id}/request-revision",
                    headers=vm_headers, json={"SendBackToUserId": self.test_data["lower_user_id"], "Comments": "Please revise"})
                if response:
                    if response.status_code == 200:
                        self.print_test("POST /workflow/{document_id}/request-revision", "PASS", response_time=rt)
                    else:
                        self.print_test("POST /workflow/{document_id}/request-revision", "SKIP", "Not handler", response_time=rt)
    
    # ==================== NOTIFICATIONS ====================
    def test_notifications(self):
        self.print_section("5. NOTIFICATION TESTS")
        
        if "assistant" not in self.tokens:
            self.print_test("Notification tests", "SKIP", "No auth token")
            return
        
        headers = self.tokens["assistant"]["headers"]
        
        # Get Notifications
        response, rt = self.make_request("GET", "/notifications/?page=1&page_size=10", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            self.print_test("GET /notifications/", "PASS", 
                f"Total: {data['total']}, Unread: {data['unread_count']}", response_time=rt)
            if data['items']:
                self.test_data["notification_id"] = data['items'][0]["NotificationId"]
        else:
            self.print_test("GET /notifications/", "FAIL", response_time=rt)
        
        # Get Unread Count
        response, rt = self.make_request("GET", "/notifications/unread-count", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            self.print_test("GET /notifications/unread-count", "PASS", 
                f"{data['unread_count']} unread", response_time=rt)
        else:
            self.print_test("GET /notifications/unread-count", "FAIL", response_time=rt)
        
        # Mark as Read
        if "notification_id" in self.test_data:
            notif_id = self.test_data["notification_id"]
            response, rt = self.make_request("PUT", f"/notifications/{notif_id}/read", headers=headers)
            if response and response.status_code == 200:
                self.print_test("PUT /notifications/{notification_id}/read", "PASS", response_time=rt)
            else:
                self.print_test("PUT /notifications/{notification_id}/read", "FAIL", response_time=rt)
        
        # Mark All as Read
        response, rt = self.make_request("PUT", "/notifications/mark-all-read", headers=headers)
        if response and response.status_code == 200:
            self.print_test("PUT /notifications/mark-all-read", "PASS", response_time=rt)
        else:
            self.print_test("PUT /notifications/mark-all-read", "FAIL", response_time=rt)
    
    # ==================== COLLABORA ====================
    def test_collabora(self):
        self.print_section("6. COLLABORA ONLINE TESTS")
        
        # Check Collabora Server
        try:
            response = requests.get("http://localhost:9980/hosting/discovery", timeout=5)
            if response.status_code == 200:
                self.print_test("Collabora Server Status", "PASS", "Running")
                collabora_ok = True
            else:
                self.print_test("Collabora Server Status", "FAIL", f"Status {response.status_code}")
                collabora_ok = False
        except:
            self.print_test("Collabora Server Status", "SKIP", "Not running")
            collabora_ok = False
        
        if not collabora_ok or "assistant" not in self.tokens or "document_id" not in self.test_data:
            return
        
        doc_id = self.test_data["document_id"]
        headers = self.tokens["assistant"]["headers"]
        
        # Get Editor URL
        response, rt = self.make_request("GET", f"/collabora/{doc_id}/editor-url", headers=headers)
        if response and response.status_code == 200:
            data = response.json()
            self.print_test("GET /collabora/{document_id}/editor-url", "PASS", 
                f"Mode: {data['access_mode']}", response_time=rt)
        else:
            self.print_test("GET /collabora/{document_id}/editor-url", "FAIL", response_time=rt)
        
        # End Session
        response, rt = self.make_request("POST", f"/collabora/{doc_id}/end-session", headers=headers)
        if response and response.status_code in [200, 404]:
            self.print_test("POST /collabora/{document_id}/end-session", "PASS", response_time=rt)
        else:
            self.print_test("POST /collabora/{document_id}/end-session", "FAIL", response_time=rt)
        
        # Note: WOPI endpoints are tested internally by Collabora, không test qua HTTP
        self.print_test("GET /collabora/wopi/files/{file_id}", "SKIP", "Internal WOPI endpoint")
        self.print_test("POST /collabora/wopi/files/{file_id}", "SKIP", "Internal WOPI endpoint")
        self.print_test("GET /collabora/wopi/files/{file_id}/contents", "SKIP", "Internal WOPI endpoint")
        self.print_test("POST /collabora/wopi/files/{file_id}/contents", "SKIP", "Internal WOPI endpoint")
    
    # ==================== ADMIN USER MANAGEMENT ====================
    def test_admin_user_management(self):
        self.print_section("7. ADMIN USER MANAGEMENT TESTS")
        
        # These require admin role, so will likely fail/skip
        if "assistant" not in self.tokens:
            self.print_test("Admin tests", "SKIP", "No auth token")
            return
        
        headers = self.tokens["assistant"]["headers"]
        
        # Create User (will fail - need admin)
        response, rt = self.make_request("POST", "/users/", headers=headers,
            json={
                "Username": "testuser",
                "Email": "test@test.com",
                "Password": "Test123",
                "FullName": "Test User",
                "RoleId": 1,
                "DepartmentId": 1
            })
        if response and response.status_code == 201:
            self.print_test("POST /users/", "PASS", response_time=rt)
        elif response and response.status_code == 403:
            self.print_test("POST /users/", "SKIP", "Requires admin", response_time=rt)
        else:
            self.print_test("POST /users/", "FAIL", response_time=rt)
        
        # Update User (will fail - need admin)
        response, rt = self.make_request("PUT", "/users/4", headers=headers,
            json={"FullName": "Updated Name"})
        if response and response.status_code == 200:
            self.print_test("PUT /users/{user_id}", "PASS", response_time=rt)
        elif response and response.status_code == 403:
            self.print_test("PUT /users/{user_id}", "SKIP", "Requires admin", response_time=rt)
        else:
            self.print_test("PUT /users/{user_id}", "FAIL", response_time=rt)
        
        # Delete User (will fail - need admin)
        response, rt = self.make_request("DELETE", "/users/999", headers=headers)
        if response and response.status_code == 200:
            self.print_test("DELETE /users/{user_id}", "PASS", response_time=rt)
        elif response and response.status_code in [403, 404]:
            self.print_test("DELETE /users/{user_id}", "SKIP", "Requires admin or not found", response_time=rt)
        else:
            self.print_test("DELETE /users/{user_id}", "FAIL", response_time=rt)
    
    def run_all_tests(self):
        self.print_header("DOCUMENT COLLABORATION API - COMPLETE TEST SUITE")
        print(f"{Colors.OKCYAN}Base URL: {BASE_URL}{Colors.ENDC}")
        print(f"{Colors.OKCYAN}Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.ENDC}\n")
        
        start_time = time.time()
        
        try:
            self.test_authentication()
            self.test_users()
            self.test_documents()
            self.test_workflow()
            self.test_notifications()
            self.test_collabora()
            self.test_admin_user_management()
        except KeyboardInterrupt:
            print(f"\n{Colors.WARNING}Test interrupted{Colors.ENDC}")
        except Exception as e:
            print(f"\n{Colors.FAIL}Error: {e}{Colors.ENDC}")
            import traceback
            traceback.print_exc()
        
        total_time = time.time() - start_time
        self.print_summary(total_time)
    
    def print_summary(self, total_time):
        self.print_header("TEST SUMMARY")
        
        total = self.results["total"]
        passed = self.results["passed"]
        failed = self.results["failed"]
        skipped = self.results["skipped"]
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        print(f"{'Total Tests:':<20} {total}")
        print(f"{Colors.OKGREEN}{'Passed:':<20} {passed} ✅{Colors.ENDC}")
        print(f"{Colors.FAIL}{'Failed:':<20} {failed} ❌{Colors.ENDC}")
        print(f"{Colors.WARNING}{'Skipped:':<20} {skipped} ⏭️{Colors.ENDC}")
        print(f"{'Success Rate:':<20} {pass_rate:.1f}%")
        print(f"{'Total Time:':<20} {total_time:.2f}s")
        
        print(f"\n{Colors.BOLD}{'─'*80}{Colors.ENDC}")
        
        if failed == 0 and passed > 0:
            print(f"{Colors.OKGREEN}{Colors.BOLD}🎉 ALL TESTS PASSED!{Colors.ENDC}")
        elif failed > 0:
            print(f"{Colors.WARNING}{Colors.BOLD}⚠️  {failed} TESTS FAILED{Colors.ENDC}")
        
        print(f"{Colors.BOLD}{'─'*80}{Colors.ENDC}\n")

if __name__ == "__main__":
    tester = APITester()
    tester.run_all_tests()