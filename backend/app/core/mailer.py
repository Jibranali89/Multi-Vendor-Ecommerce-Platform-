"""Sends the verification email.

If SMTP_* settings are missing in .env, the link is printed in the backend terminal
instead (DEV MODE) so the project can be demoed without any email account.
"""
import html
import smtplib
from email.message import EmailMessage
from app.core.config import settings


def _smtp_ready() -> bool:
    return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


def _print_link(to: str, link: str, reason: str):
    bar = "=" * 70
    print("\n" + bar + "\n[" + reason + "] Verification link for " + to + ":\n" + link + "\n" + bar + "\n",
          flush=True)


def send_verification_email(to: str, name: str, link: str):
    if not _smtp_ready():
        _print_link(to, link, "DEV MODE - SMTP not configured")
        return

    hours = str(settings.VERIFY_TOKEN_EXPIRE_HOURS)
    msg = EmailMessage()
    msg["Subject"] = "Verify your ShopSphere account"
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = to
    msg.set_content("Hi " + name + ",\n\nWelcome to ShopSphere! Please verify your email:\n" + link +
                    "\n\nThis link is valid for " + hours + " hours.\nIf you did not sign up, ignore this email.")
    msg.add_alternative(
        '<div style="font-family:Arial,sans-serif;max-width:480px;margin:auto">'
        '<h2 style="color:#6C4CF1">🛍️ ShopSphere</h2>'
        '<p>Hi ' + html.escape(name) + ',</p>'
        '<p>Welcome! Please confirm your email address to activate your account.</p>'
        '<p><a href="' + link + '" style="background:#6C4CF1;color:#fff;padding:12px 22px;'
        'border-radius:8px;text-decoration:none;font-weight:bold">Verify my email</a></p>'
        '<p style="color:#777;font-size:13px">Or open this link: ' + link + '<br>'
        'Valid for ' + hours + ' hours. If you did not sign up, ignore this email.</p></div>',
        subtype="html")
    try:
        if settings.SMTP_PORT == 465:
            with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as s:
                s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                s.send_message(msg)
        else:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as s:
                s.starttls()
                s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                s.send_message(msg)
        print("[EMAIL] verification mail sent to " + to, flush=True)
    except Exception as exc:                      # never break registration because of email
        print("[EMAIL ERROR] " + str(exc), flush=True)
        _print_link(to, link, "FALLBACK - email failed")
