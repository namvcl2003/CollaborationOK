import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from jinja2 import Template
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending email notifications"""

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str = None
    ):
        """Send email using SMTP"""
        if not settings.ENABLE_EMAIL_NOTIFICATIONS:
            logger.info("Email notifications are disabled")
            return False

        if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
            logger.warning("SMTP credentials not configured")
            return False

        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
            message["To"] = to_email

            # Add text and HTML parts
            if text_content:
                part1 = MIMEText(text_content, "plain", "utf-8")
                message.attach(part1)

            part2 = MIMEText(html_content, "html", "utf-8")
            message.attach(part2)

            # Send email
            await aiosmtplib.send(
                message,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                start_tls=True,
            )

            logger.info(f"Email sent successfully to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False

    @staticmethod
    async def send_document_assignment_email(
        to_email: str,
        user_name: str,
        document_title: str,
        document_number: str,
        assigned_by: str,
        document_link: str
    ):
        """Send email when a document is assigned"""
        subject = f"Văn bản mới được giao: {document_title}"

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .content {
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }
                .button {
                    display: inline-block;
                    padding: 12px 30px;
                    background: #667eea;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }
                .info-box {
                    background: white;
                    padding: 15px;
                    border-left: 4px solid #667eea;
                    margin: 15px 0;
                }
                .footer {
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📄 Văn bản mới được giao</h1>
                </div>
                <div class="content">
                    <p>Xin chào <strong>{{ user_name }}</strong>,</p>
                    <p>Bạn có một văn bản mới cần xem xét và xử lý:</p>

                    <div class="info-box">
                        <p><strong>Tiêu đề:</strong> {{ document_title }}</p>
                        <p><strong>Số văn bản:</strong> {{ document_number }}</p>
                        <p><strong>Người giao:</strong> {{ assigned_by }}</p>
                    </div>

                    <p>Vui lòng truy cập hệ thống để xem chi tiết và thực hiện các thao tác cần thiết.</p>

                    <a href="{{ document_link }}" class="button">Xem văn bản</a>

                    <p style="margin-top: 30px; font-size: 14px; color: #666;">
                        Trân trọng,<br>
                        <strong>Hệ thống Quản lý Văn bản</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>Email này được gửi tự động. Vui lòng không trả lời email này.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(html_template)
        html_content = template.render(
            user_name=user_name,
            document_title=document_title,
            document_number=document_number,
            assigned_by=assigned_by,
            document_link=document_link
        )

        text_content = f"""
Xin chào {user_name},

Bạn có một văn bản mới cần xem xét và xử lý:

Tiêu đề: {document_title}
Số văn bản: {document_number}
Người giao: {assigned_by}

Vui lòng truy cập hệ thống để xem chi tiết: {document_link}

Trân trọng,
Hệ thống Quản lý Văn bản
        """

        return await EmailService.send_email(to_email, subject, html_content, text_content)

    @staticmethod
    async def send_document_approved_email(
        to_email: str,
        user_name: str,
        document_title: str,
        document_number: str,
        approved_by: str,
        document_link: str
    ):
        """Send email when a document is approved"""
        subject = f"Văn bản đã được phê duyệt: {document_title}"

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
                    color: white;
                    padding: 30px 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .content {
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }
                .button {
                    display: inline-block;
                    padding: 12px 30px;
                    background: #10b981;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }
                .info-box {
                    background: white;
                    padding: 15px;
                    border-left: 4px solid #10b981;
                    margin: 15px 0;
                }
                .success-icon {
                    font-size: 48px;
                    margin-bottom: 10px;
                }
                .footer {
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="success-icon">✅</div>
                    <h1>Văn bản đã được phê duyệt</h1>
                </div>
                <div class="content">
                    <p>Xin chào <strong>{{ user_name }}</strong>,</p>
                    <p>Văn bản của bạn đã được phê duyệt thành công!</p>

                    <div class="info-box">
                        <p><strong>Tiêu đề:</strong> {{ document_title }}</p>
                        <p><strong>Số văn bản:</strong> {{ document_number }}</p>
                        <p><strong>Người phê duyệt:</strong> {{ approved_by }}</p>
                    </div>

                    <p>Bạn có thể truy cập hệ thống để xem chi tiết văn bản.</p>

                    <a href="{{ document_link }}" class="button">Xem văn bản</a>

                    <p style="margin-top: 30px; font-size: 14px; color: #666;">
                        Trân trọng,<br>
                        <strong>Hệ thống Quản lý Văn bản</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>Email này được gửi tự động. Vui lòng không trả lời email này.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(html_template)
        html_content = template.render(
            user_name=user_name,
            document_title=document_title,
            document_number=document_number,
            approved_by=approved_by,
            document_link=document_link
        )

        text_content = f"""
Xin chào {user_name},

Văn bản của bạn đã được phê duyệt thành công!

Tiêu đề: {document_title}
Số văn bản: {document_number}
Người phê duyệt: {approved_by}

Xem chi tiết: {document_link}

Trân trọng,
Hệ thống Quản lý Văn bản
        """

        return await EmailService.send_email(to_email, subject, html_content, text_content)

    @staticmethod
    async def send_document_rejected_email(
        to_email: str,
        user_name: str,
        document_title: str,
        document_number: str,
        rejected_by: str,
        reason: str,
        document_link: str
    ):
        """Send email when a document is rejected"""
        subject = f"Văn bản bị từ chối: {document_title}"

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
                    color: white;
                    padding: 30px 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .content {
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }
                .button {
                    display: inline-block;
                    padding: 12px 30px;
                    background: #ef4444;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }
                .info-box {
                    background: white;
                    padding: 15px;
                    border-left: 4px solid #ef4444;
                    margin: 15px 0;
                }
                .reason-box {
                    background: #fee2e2;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 15px 0;
                }
                .footer {
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>❌ Văn bản bị từ chối</h1>
                </div>
                <div class="content">
                    <p>Xin chào <strong>{{ user_name }}</strong>,</p>
                    <p>Văn bản của bạn đã bị từ chối:</p>

                    <div class="info-box">
                        <p><strong>Tiêu đề:</strong> {{ document_title }}</p>
                        <p><strong>Số văn bản:</strong> {{ document_number }}</p>
                        <p><strong>Người từ chối:</strong> {{ rejected_by }}</p>
                    </div>

                    <div class="reason-box">
                        <p><strong>Lý do từ chối:</strong></p>
                        <p>{{ reason }}</p>
                    </div>

                    <p>Vui lòng xem xét lý do và chỉnh sửa văn bản nếu cần thiết.</p>

                    <a href="{{ document_link }}" class="button">Xem văn bản</a>

                    <p style="margin-top: 30px; font-size: 14px; color: #666;">
                        Trân trọng,<br>
                        <strong>Hệ thống Quản lý Văn bản</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>Email này được gửi tự động. Vui lòng không trả lời email này.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(html_template)
        html_content = template.render(
            user_name=user_name,
            document_title=document_title,
            document_number=document_number,
            rejected_by=rejected_by,
            reason=reason,
            document_link=document_link
        )

        text_content = f"""
Xin chào {user_name},

Văn bản của bạn đã bị từ chối:

Tiêu đề: {document_title}
Số văn bản: {document_number}
Người từ chối: {rejected_by}

Lý do từ chối:
{reason}

Vui lòng xem xét và chỉnh sửa: {document_link}

Trân trọng,
Hệ thống Quản lý Văn bản
        """

        return await EmailService.send_email(to_email, subject, html_content, text_content)

    @staticmethod
    async def send_document_overdue_email(
        to_email: str,
        user_name: str,
        document_title: str,
        document_number: str,
        due_date: str,
        document_link: str
    ):
        """Send email when a document is overdue"""
        subject = f"⚠️ Văn bản quá hạn: {document_title}"

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
                    color: white;
                    padding: 30px 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .content {
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }
                .button {
                    display: inline-block;
                    padding: 12px 30px;
                    background: #f59e0b;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }
                .info-box {
                    background: white;
                    padding: 15px;
                    border-left: 4px solid #f59e0b;
                    margin: 15px 0;
                }
                .warning-box {
                    background: #fef3c7;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 15px 0;
                    text-align: center;
                }
                .footer {
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>⚠️ Cảnh báo văn bản quá hạn</h1>
                </div>
                <div class="content">
                    <p>Xin chào <strong>{{ user_name }}</strong>,</p>

                    <div class="warning-box">
                        <h2 style="color: #d97706; margin: 0;">Văn bản đã quá hạn xử lý!</h2>
                    </div>

                    <p>Văn bản sau đây đã vượt quá thời hạn xử lý:</p>

                    <div class="info-box">
                        <p><strong>Tiêu đề:</strong> {{ document_title }}</p>
                        <p><strong>Số văn bản:</strong> {{ document_number }}</p>
                        <p><strong>Hạn xử lý:</strong> {{ due_date }}</p>
                    </div>

                    <p><strong>Vui lòng xử lý ngay để tránh ảnh hưởng đến tiến độ công việc.</strong></p>

                    <a href="{{ document_link }}" class="button">Xử lý ngay</a>

                    <p style="margin-top: 30px; font-size: 14px; color: #666;">
                        Trân trọng,<br>
                        <strong>Hệ thống Quản lý Văn bản</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>Email này được gửi tự động. Vui lòng không trả lời email này.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(html_template)
        html_content = template.render(
            user_name=user_name,
            document_title=document_title,
            document_number=document_number,
            due_date=due_date,
            document_link=document_link
        )

        text_content = f"""
⚠️ CẢNH BÁO VĂN BẢN QUÁ HẠN

Xin chào {user_name},

Văn bản sau đã vượt quá thời hạn xử lý:

Tiêu đề: {document_title}
Số văn bản: {document_number}
Hạn xử lý: {due_date}

Vui lòng xử lý ngay: {document_link}

Trân trọng,
Hệ thống Quản lý Văn bản
        """

        return await EmailService.send_email(to_email, subject, html_content, text_content)

    @staticmethod
    async def send_document_revision_email(
        to_email: str,
        user_name: str,
        document_title: str,
        document_number: str,
        requested_by: str,
        comments: str,
        document_link: str
    ):
        """Send email when document revision is requested"""
        subject = f"Yêu cầu sửa đổi văn bản: {document_title}"

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #f59e0b 0%, #f97316 100%);
                    color: white;
                    padding: 30px 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .content {
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }
                .button {
                    display: inline-block;
                    padding: 12px 30px;
                    background: #f59e0b;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }
                .info-box {
                    background: white;
                    padding: 15px;
                    border-left: 4px solid #f59e0b;
                    margin: 15px 0;
                }
                .comments-box {
                    background: #fef3c7;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 15px 0;
                }
                .footer {
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✏️ Yêu cầu sửa đổi văn bản</h1>
                </div>
                <div class="content">
                    <p>Xin chào <strong>{{ user_name }}</strong>,</p>
                    <p>Văn bản của bạn cần được chỉnh sửa:</p>

                    <div class="info-box">
                        <p><strong>Tiêu đề:</strong> {{ document_title }}</p>
                        <p><strong>Số văn bản:</strong> {{ document_number }}</p>
                        <p><strong>Người yêu cầu:</strong> {{ requested_by }}</p>
                    </div>

                    <div class="comments-box">
                        <p><strong>Ghi chú sửa đổi:</strong></p>
                        <p>{{ comments }}</p>
                    </div>

                    <p>Vui lòng xem xét và chỉnh sửa văn bản theo yêu cầu.</p>

                    <a href="{{ document_link }}" class="button">Chỉnh sửa văn bản</a>

                    <p style="margin-top: 30px; font-size: 14px; color: #666;">
                        Trân trọng,<br>
                        <strong>Hệ thống Quản lý Văn bản</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>Email này được gửi tự động. Vui lòng không trả lời email này.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(html_template)
        html_content = template.render(
            user_name=user_name,
            document_title=document_title,
            document_number=document_number,
            requested_by=requested_by,
            comments=comments,
            document_link=document_link
        )

        text_content = f"""
Xin chào {user_name},

Văn bản của bạn cần được chỉnh sửa:

Tiêu đề: {document_title}
Số văn bản: {document_number}
Người yêu cầu: {requested_by}

Ghi chú sửa đổi:
{comments}

Vui lòng chỉnh sửa: {document_link}

Trân trọng,
Hệ thống Quản lý Văn bản
        """

        return await EmailService.send_email(to_email, subject, html_content, text_content)

    @staticmethod
    async def send_document_submitted_email(
        to_email: str,
        user_name: str,
        document_title: str,
        document_number: str,
        submitted_by: str,
        document_link: str
    ):
        """Send email when a subordinate submits a document"""
        subject = f"Văn bản mới được gửi đến: {document_title}"

        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
                    color: white;
                    padding: 30px 20px;
                    border-radius: 10px 10px 0 0;
                    text-align: center;
                }
                .content {
                    background: #f9fafb;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }
                .button {
                    display: inline-block;
                    padding: 12px 30px;
                    background: #3b82f6;
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin-top: 20px;
                }
                .info-box {
                    background: white;
                    padding: 15px;
                    border-left: 4px solid #3b82f6;
                    margin: 15px 0;
                }
                .footer {
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📨 Văn bản mới được gửi đến</h1>
                </div>
                <div class="content">
                    <p>Xin chào <strong>{{ user_name }}</strong>,</p>
                    <p>Bạn có một văn bản mới được gửi đến từ cấp dưới:</p>

                    <div class="info-box">
                        <p><strong>Tiêu đề:</strong> {{ document_title }}</p>
                        <p><strong>Số văn bản:</strong> {{ document_number }}</p>
                        <p><strong>Người gửi:</strong> {{ submitted_by }}</p>
                    </div>

                    <p>Vui lòng xem xét và thực hiện các thao tác phê duyệt cần thiết.</p>

                    <a href="{{ document_link }}" class="button">Xem văn bản</a>

                    <p style="margin-top: 30px; font-size: 14px; color: #666;">
                        Trân trọng,<br>
                        <strong>Hệ thống Quản lý Văn bản</strong>
                    </p>
                </div>
                <div class="footer">
                    <p>Email này được gửi tự động. Vui lòng không trả lời email này.</p>
                </div>
            </div>
        </body>
        </html>
        """

        template = Template(html_template)
        html_content = template.render(
            user_name=user_name,
            document_title=document_title,
            document_number=document_number,
            submitted_by=submitted_by,
            document_link=document_link
        )

        text_content = f"""
Xin chào {user_name},

Bạn có một văn bản mới được gửi đến từ cấp dưới:

Tiêu đề: {document_title}
Số văn bản: {document_number}
Người gửi: {submitted_by}

Vui lòng xem xét và phê duyệt: {document_link}

Trân trọng,
Hệ thống Quản lý Văn bản
        """

        return await EmailService.send_email(to_email, subject, html_content, text_content)
