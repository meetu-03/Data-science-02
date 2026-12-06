

# Sending text email using Gmail SMTP

import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# Sender and receiver details

sender_email = "padaliyameet8978@gmail.com"
receiver_email = "padaliyameet558@gmail.com"
app_password = "eciy txms ykeu kagk"

# Create email

message = MIMEMultipart()
message["From"] = sender_email
message["To"] = receiver_email
message["Subject"] = "Test Email From Python"

body = """Hello!

This is a test email from Python SMTP library.
"""

message.attach(MIMEText(body, "plain"))

try:

    # Gmail SMTP connection

    context = ssl.create_default_context()

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:

        server.ehlo()

        # Secure connection
        server.starttls(context=context)

        server.ehlo()

        # Login
        server.login(sender_email, app_password)

        # Send email
        server.send_message(message)

        print("Email sent successfully!")

except smtplib.SMTPAuthenticationError as e:
    print("Authentication failed:", e)

except smtplib.SMTPServerDisconnected as e:
    print("Gmail server disconnected:", e)

except Exception as e:
    print("Failed to send email:", e)
