# utils/email_sender.py
import smtplib
from email.message import EmailMessage
import os

def send_bill_email(to_email, subject, body, attachment_path):
    try:
        # Gmail SMTP settings
        smtp_server = "smtp.gmail.com"
        smtp_port = 587

        # Replace with your Gmail and app password
        sender_email = "idrishmohamed114@gmail.com"
        app_password = "xxqqhwfipputpkqa"

        # Create the email
        msg = EmailMessage()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.set_content(body)

        # Add PDF attachment
        with open(attachment_path, 'rb') as f:
            file_data = f.read()
            file_name = os.path.basename(attachment_path)

        msg.add_attachment(file_data, maintype='application', subtype='pdf', filename=file_name)

        # Send the email
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)

        return True

    except Exception as e:
        print("❌ Email sending failed:", e)
        return False
