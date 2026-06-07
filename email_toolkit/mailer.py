"""Email sending via Playwright browser automation (Outlook Web).

This module provides two sending backends:
1. Playwright-based Outlook Web automation (default, requires state.json)
2. SMTP-based sending (optional, requires SMTP config in .env)

All sending is gated behind explicit confirmation.
"""

import os
import time
from typing import Optional

from .renderer import RenderedEmail


def send_via_playwright(
    email: RenderedEmail,
    state_path: str = "state.json",
    delay_seconds: float = 2.0,
    headless: bool = False,
) -> tuple[bool, str]:
    """Send a single email via Playwright Outlook Web automation.

    Returns (success, message).
    """
    if not os.path.exists(state_path):
        return False, f"Browser session not found: {state_path}. Run login script first."

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False, "playwright not installed. Run: pip install playwright && playwright install chromium"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(storage_state=state_path)
            page = context.new_page()

            page.goto("https://outlook.office.com/mail/inbox")
            page.wait_for_timeout(5000)

            # Click New mail
            page.locator("button:has-text('New mail')").first.click()
            page.wait_for_timeout(2000)

            # Fill To
            page.get_by_label("To", exact=True).fill(email.to_email)
            page.keyboard.press("Enter")
            page.wait_for_timeout(800)

            # Fill Subject
            page.get_by_placeholder("Add a subject").fill(email.subject)
            page.wait_for_timeout(500)

            # Fill Body
            page.locator("div[aria-label*='Message body']").click()
            page.keyboard.type(email.body)
            page.wait_for_timeout(1000)

            # Attach file if present
            if email.attachment_path and os.path.exists(email.attachment_path):
                file_input = page.locator("input[type='file']").nth(1)
                file_input.set_input_files(email.attachment_path)
                page.wait_for_timeout(3000)

            # Send
            page.locator("button:has-text('Send')").first.click()
            page.wait_for_timeout(3000)

            browser.close()

        if delay_seconds > 0:
            time.sleep(delay_seconds)

        return True, "sent"

    except Exception as e:
        return False, str(e)


def send_via_smtp(
    email: RenderedEmail,
    smtp_host: str,
    smtp_port: int,
    smtp_username: str,
    smtp_password: str,
    sender_email: str,
    sender_name: str = "",
) -> tuple[bool, str]:
    """Send a single email via SMTP.

    Returns (success, message).
    """
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart

    try:
        msg = MIMEMultipart()
        msg["From"] = f"{sender_name} <{sender_email}>" if sender_name else sender_email
        msg["To"] = email.to_email
        msg["Subject"] = email.subject
        msg.attach(MIMEText(email.body, "plain", "utf-8"))

        # Attach file if present
        if email.attachment_path and os.path.exists(email.attachment_path):
            from email.mime.base import MIMEBase
            from email import encoders
            with open(email.attachment_path, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={os.path.basename(email.attachment_path)}",
                )
                msg.attach(part)

        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.send_message(msg)

        return True, "sent"

    except Exception as e:
        return False, str(e)
