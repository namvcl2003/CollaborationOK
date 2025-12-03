"""
Test script to verify email functionality
Run this to test if email sending works
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.email_service import EmailService
from app.config import settings

async def test_email():
    """Test sending email"""
    print("=" * 60)
    print("EMAIL CONFIGURATION TEST")
    print("=" * 60)

    # Print config
    print(f"\n📧 SMTP Configuration:")
    print(f"  Host: {settings.SMTP_HOST}")
    print(f"  Port: {settings.SMTP_PORT}")
    print(f"  User: {settings.SMTP_USER}")
    print(f"  From: {settings.SMTP_FROM_EMAIL}")
    print(f"  Enabled: {settings.ENABLE_EMAIL_NOTIFICATIONS}")
    print(f"  Password: {'*' * len(settings.SMTP_PASSWORD) if settings.SMTP_PASSWORD else 'NOT SET'}")

    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print("\n❌ ERROR: SMTP credentials not configured!")
        print("Please set SMTP_USER and SMTP_PASSWORD in .env file")
        return False

    if not settings.ENABLE_EMAIL_NOTIFICATIONS:
        print("\n⚠️ WARNING: Email notifications are disabled!")
        print("Set ENABLE_EMAIL_NOTIFICATIONS=true in .env")
        return False

    # Get test email
    test_email = input("\n✉️ Enter test email address: ").strip()
    if not test_email:
        test_email = settings.SMTP_USER
        print(f"Using default: {test_email}")

    print(f"\n🚀 Sending test email to: {test_email}")
    print("Please wait...\n")

    try:
        # Test assignment email
        result = await EmailService.send_document_assignment_email(
            to_email=test_email,
            user_name="Nguyễn Văn Test",
            document_title="Công văn thử nghiệm",
            document_number="CV-TEST-001/2024",
            assigned_by="Trần Văn Admin",
            document_link="http://localhost:3000/documents/1"
        )

        if result:
            print("✅ Email sent successfully!")
            print(f"📬 Check your inbox at: {test_email}")
            print("📁 Also check SPAM folder if you don't see it")
            return True
        else:
            print("❌ Email sending failed!")
            print("Check the error messages above")
            return False

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n🧪 EMAIL SERVICE TEST\n")
    success = asyncio.run(test_email())

    print("\n" + "=" * 60)
    if success:
        print("✅ TEST PASSED - Email system is working!")
        print("\n💡 Next steps:")
        print("  1. Check your email inbox")
        print("  2. If not found, check SPAM folder")
        print("  3. If using Gmail, verify App Password is correct")
    else:
        print("❌ TEST FAILED - Email system not working")
        print("\n🔧 Troubleshooting:")
        print("  1. Verify SMTP credentials in .env")
        print("  2. For Gmail, use App Password (not regular password)")
        print("  3. Check firewall/network settings")
        print("  4. Try different SMTP port (587 or 465)")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
