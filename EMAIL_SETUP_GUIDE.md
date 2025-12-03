# 📧 Hướng dẫn cấu hình Email Notifications

## Tổng quan
Hệ thống đã được tích hợp gửi email tự động cho các sự kiện sau:
1. ✅ Khi có thông báo mới
2. ✅ Khi được giao công việc
3. ✅ Khi văn bản được phê duyệt/từ chối
4. ✅ Khi văn bản quá hạn (kiểm tra tự động mỗi ngày lúc 9:00 AM)

---

## 🔧 Cấu hình Email

### Bước 1: Cấu hình SMTP trong file `.env`

File `.env` đã được cấu hình sẵn với Gmail SMTP:

```env
# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
SMTP_FROM_NAME=Document Collaboration System
ENABLE_EMAIL_NOTIFICATIONS=true
```

### Bước 2: Lấy App Password từ Google

**QUAN TRỌNG:** Không sử dụng mật khẩu Gmail thông thường. Phải sử dụng **App Password**

#### Hướng dẫn tạo App Password:

1. Truy cập [Google Account Security](https://myaccount.google.com/security)
2. Bật **2-Step Verification** (xác thực 2 bước)
3. Tìm **App passwords** (Mật khẩu ứng dụng)
4. Chọn:
   - App: **Mail**
   - Device: **Other** (nhập "Document System")
5. Click **Generate** → Copy mật khẩu 16 ký tự
6. Paste vào `SMTP_PASSWORD` trong file `.env`

#### Ví dụ cấu hình:
```env
SMTP_USER=company@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop  # 16 ký tự từ Google
SMTP_FROM_EMAIL=company@gmail.com
SMTP_FROM_NAME=Hệ thống Quản lý Văn bản ABC
```

### Bước 3: Cài đặt thư viện Python

```bash
cd Collaboration-main
pip install -r requirements.txt
```

Các thư viện email đã được thêm:
- `aiosmtplib==3.0.1` - SMTP client bất đồng bộ
- `jinja2==3.1.2` - Template engine cho email HTML
- `apscheduler==3.10.4` - Scheduler cho task tự động

---

## 🎨 Email Templates

Hệ thống có 4 loại email template đẹp mắt với gradient và responsive:

### 1. Email Giao Việc (Assignment)
- 🎨 **Màu:** Blue gradient
- 📋 **Nội dung:** Thông tin văn bản, người giao, link xem chi tiết
- 🔗 **CTA Button:** "Xem văn bản"

### 2. Email Phê Duyệt (Approved)
- 🎨 **Màu:** Green gradient
- ✅ **Icon:** Success checkmark
- 📋 **Nội dung:** Thông tin văn bản, người phê duyệt

### 3. Email Từ Chối (Rejected)
- 🎨 **Màu:** Red gradient
- ❌ **Icon:** Rejection mark
- 📋 **Nội dung:** Thông tin văn bản, lý do từ chối, người từ chối

### 4. Email Quá Hạn (Overdue)
- 🎨 **Màu:** Orange/Yellow gradient
- ⚠️ **Icon:** Warning icon
- 📋 **Nội dung:** Cảnh báo quá hạn, hạn xử lý, yêu cầu xử lý ngay

---

## 🤖 Scheduled Tasks (Tác vụ tự động)

### Task 1: Kiểm tra Văn Bản Quá Hạn
- **Thời gian:** Mỗi ngày lúc 9:00 AM
- **Chức năng:**
  - Tìm các assignment quá hạn chưa hoàn thành
  - Gửi email cảnh báo tới người được giao
  - Log kết quả kiểm tra

### Task 2: Nhắc Nhở Sắp Đến Hạn (Tùy chọn)
- **Thời gian:** Có thể cấu hình (hiện đã code sẵn)
- **Chức năng:** Nhắc nhở văn bản sắp đến hạn trong 24h

#### Cấu hình Task trong `scheduler_service.py`:
```python
# Thay đổi thời gian chạy
SchedulerService.scheduler.add_job(
    SchedulerService.check_overdue_documents,
    trigger=CronTrigger(hour=9, minute=0),  # 9:00 AM
    id='check_overdue_documents',
    name='Check overdue documents daily',
    replace_existing=True
)
```

---

## 🧪 Testing

### Test gửi email thủ công:

```python
# Trong Python shell hoặc test file
from app.services.email_service import EmailService
import asyncio

async def test_email():
    result = await EmailService.send_document_assignment_email(
        to_email="test@example.com",
        user_name="Nguyễn Văn A",
        document_title="Công văn số 123",
        document_number="CV-123/2024",
        assigned_by="Trần Văn B",
        document_link="http://localhost:3000/documents/1"
    )
    print(f"Email sent: {result}")

asyncio.run(test_email())
```

### Test scheduled task:

Uncomment dòng trong `scheduler_service.py` để test mỗi 5 phút:
```python
# Test mode - chạy mỗi 5 phút
SchedulerService.scheduler.add_job(
    SchedulerService.check_overdue_documents,
    'interval',
    minutes=5,
    id='check_overdue_documents_test'
)
```

---

## 🐛 Troubleshooting

### Lỗi: "Authentication failed"
**Nguyên nhân:** Sai mật khẩu hoặc chưa bật 2FA
**Giải pháp:**
1. Kiểm tra App Password đã copy đúng chưa
2. Kiểm tra đã bật 2-Step Verification
3. Tạo lại App Password mới

### Lỗi: "SMTPServerDisconnected"
**Nguyên nhân:** SMTP server không phản hồi
**Giải pháp:**
1. Kiểm tra kết nối internet
2. Kiểm tra firewall có block port 587 không
3. Thử đổi `SMTP_PORT` từ 587 → 465 (SSL)

### Email không được gửi
**Kiểm tra:**
1. `ENABLE_EMAIL_NOTIFICATIONS=true` trong `.env`
2. User có email trong database không
3. Check logs: `tail -f backend.log`

### Email vào Spam
**Giải pháp:**
1. Sử dụng domain email chính thức (không phải Gmail)
2. Cấu hình SPF, DKIM records
3. Sử dụng dịch vụ email chuyên nghiệp (SendGrid, AWS SES)

---

## 📊 Logs và Monitoring

### Xem logs:
```bash
# Real-time logs
tail -f Collaboration-main/backend.log

# Grep email logs
grep "email" backend.log

# Grep scheduler logs
grep "scheduler\|overdue" backend.log
```

### Log Messages:
- ✅ `"Email sent successfully to {email}"` - Email gửi thành công
- ❌ `"Failed to send email to {email}"` - Email gửi thất bại
- 📅 `"Starting overdue documents check..."` - Scheduler chạy
- 📊 `"Found {count} overdue documents"` - Số văn bản quá hạn

---

## 🚀 Production Setup

### Sử dụng dịch vụ Email chuyên nghiệp:

#### 1. **SendGrid** (Khuyến nghị)
```env
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=SG.your-api-key
```

#### 2. **AWS SES**
```env
SMTP_HOST=email-smtp.us-east-1.amazonaws.com
SMTP_PORT=587
SMTP_USER=your-access-key
SMTP_PASSWORD=your-secret-key
```

#### 3. **Mailgun**
```env
SMTP_HOST=smtp.mailgun.org
SMTP_PORT=587
SMTP_USER=postmaster@your-domain.com
SMTP_PASSWORD=your-password
```

### Best Practices:
1. ✅ Sử dụng email domain riêng (@company.com)
2. ✅ Cấu hình SPF, DKIM, DMARC records
3. ✅ Monitor email delivery rate
4. ✅ Implement retry logic cho failed emails
5. ✅ Log tất cả email activities

---

## 📝 Customization

### Thay đổi nội dung email:

Edit file: `app/services/email_service.py`

```python
# Thay đổi template HTML
html_template = """
<!DOCTYPE html>
<html>
...your custom HTML...
</html>
"""
```

### Thay đổi thời gian scheduler:

Edit file: `app/services/scheduler_service.py`

```python
# Chạy 2 lần/ngày (9 AM và 5 PM)
SchedulerService.scheduler.add_job(
    SchedulerService.check_overdue_documents,
    trigger=CronTrigger(hour='9,17', minute=0),
    ...
)
```

---

## ✅ Checklist

- [ ] Cấu hình SMTP trong `.env`
- [ ] Tạo App Password từ Google
- [ ] Cài đặt dependencies: `pip install -r requirements.txt`
- [ ] Test gửi email thủ công
- [ ] Kiểm tra scheduler có chạy không
- [ ] Kiểm tra logs
- [ ] Test với production email provider
- [ ] Cấu hình DNS records (SPF, DKIM)
- [ ] Monitor email delivery rate

---

## 📞 Support

Nếu gặp vấn đề, kiểm tra:
1. Backend logs: `backend.log`
2. Python error stack trace
3. SMTP connection test
4. Email provider dashboard

**Good luck! 🚀**
