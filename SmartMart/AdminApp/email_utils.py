# AdminApp/email_utils.py
from django.core.mail import send_mail
from django.conf import settings

def send_survey_email(to_email, customer_name, product_name, quantity, sales, survey_link):
    """
    Sends booking confirmation + survey link to the customer.
    """
    subject = f"SmartMart Booking Confirmation — {product_name}"
    message = (
        f"Hi {customer_name},\n\n"
        f"Your booking for {product_name} ({quantity} pcs) has been confirmed! 🎉\n\n"
        f"Total Amount: ₹{sales}\n\n"
        f"To avail an exclusive discount, please complete this quick survey:\n{survey_link}\n\n"
        "Thank you for choosing SmartMart ❤️"
    )
    from_email = settings.EMAIL_HOST_USER
    recipient_list = [to_email]
    send_mail(subject, message, from_email, recipient_list, fail_silently=False)
