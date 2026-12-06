"""Zero-dependency Gmail SMTP SSL mailer (smtp.gmail.com:465)."""

from __future__ import annotations

import email.utils
import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

LOGGER = logging.getLogger(__name__)

GMAIL_SMTP_HOST = "smtp.gmail.com"
GMAIL_SMTP_PORT = 465


def build_mime_message(
    *,
    sender: str,
    recipients: list[str],
    subject: str,
    plain_text: str,
    html_body: str,
) -> MIMEMultipart:
    """Build a multipart/alternative MIME message containing plain-text and HTML parts."""
    if not sender:
        raise ValueError("GMAIL_SENDER must be set")
    if not recipients:
        raise ValueError("GMAIL_RECIPIENT must include at least one email address")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"Intel Briefing <{sender}>"
    msg["To"] = ", ".join(recipients)
    msg["Date"] = email.utils.formatdate(localtime=True)
    msg["Message-ID"] = email.utils.make_msgid()

    # Attach plain text first, HTML second (RFC 2046 preferred order).
    msg.attach(MIMEText(plain_text, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))
    return msg


def send_gmail_ssl(
    *,
    sender: str,
    app_password: str,
    recipients: list[str],
    subject: str,
    plain_text: str,
    html_body: str,
    timeout: float = 30.0,
) -> None:
    """Send multipart HTML + plain-text email via Gmail SMTP SSL (smtp.gmail.com:465)."""
    if not app_password:
        raise ValueError("GMAIL_APP_PASSWORD must be set")

    message = build_mime_message(
        sender=sender,
        recipients=recipients,
        subject=subject,
        plain_text=plain_text,
        html_body=html_body,
    )

    context = ssl.create_default_context()
    LOGGER.info(
        "Connecting to %s:%d via SMTP_SSL to deliver briefing to %d recipient(s)",
        GMAIL_SMTP_HOST,
        GMAIL_SMTP_PORT,
        len(recipients),
    )
    with smtplib.SMTP_SSL(
        GMAIL_SMTP_HOST,
        GMAIL_SMTP_PORT,
        timeout=timeout,
        context=context,
    ) as server:
        server.login(sender, app_password)
        server.sendmail(sender, recipients, message.as_string())
    LOGGER.info("Email delivered successfully via Gmail SMTP SSL")
