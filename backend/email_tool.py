import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from backend.utils import get_gmail_service

def send_email_via_gmail(to_email, subject, body, attachment_bytes=None, attachment_filename=None):
    try:
        service = get_gmail_service()
        
        message = MIMEMultipart()
        message['To'] = to_email
        message['Subject'] = subject
        
        msg_body = MIMEText(body, 'plain')
        message.attach(msg_body)
        
        # Attach file if provided
        if attachment_bytes and attachment_filename:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment_bytes)
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename="{attachment_filename}"'
            )
            message.attach(part)
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Call Gmail API
        send_message = (service.users().messages().send(
            userId="me",
            body={'raw': raw_message}
        ).execute())
        
        return f"Email sent successfully! (Message Id: {send_message['id']})"
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"Failed to send email: {str(e)}"
