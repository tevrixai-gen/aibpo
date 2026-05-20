class EmailService:

    @staticmethod
    def send_email(to_email: str, subject: str, body: str):
        return {
            "success": True,
            "message": f"Email sent to {to_email}"
        }

class SMSService:

    @staticmethod
    def send_sms(phone_number: str, message: str):
        return {
            "success": True,
            "message": f"SMS sent to {phone_number}"
        }

from app.services.notification.email_service import EmailService
from app.services.notification.sms_service import SMSService


class NotificationService:

    @staticmethod
    def send_notification(notification_type: str, recipient: str, message: str):
        if notification_type == "email":
            return EmailService.send_email(recipient, "Notification", message)

        if notification_type == "sms":
            return SMSService.send_sms(recipient, message)

        return {
            "success": False,
            "message": "Unsupported notification type"
        }