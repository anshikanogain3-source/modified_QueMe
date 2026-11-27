import smtplib
from email.message import EmailMessage
from html import escape
from zoneinfo import ZoneInfo

from flask import current_app


def _branded_html(heading, content):
    return (
        "<!doctype html><html><body style='margin:0;padding:0;background:#f3f6fb;'>"
        "<table role='presentation' width='100%' cellspacing='0' cellpadding='0' border='0' "
        "style='background:#f3f6fb;padding:28px 12px;font-family:Arial,Helvetica,sans-serif;color:#24324a;'>"
        "<tr><td align='center'><table role='presentation' width='600' cellspacing='0' cellpadding='0' border='0' "
        "style='width:100%;max-width:600px;background:#ffffff;border:1px solid #e3e9f2;border-radius:12px;'>"
        "<tr><td style='padding:24px 32px;background:#142847;color:#ffffff;border-radius:12px 12px 0 0;'>"
        "<div style='font-size:22px;font-weight:700;letter-spacing:.3px;'>QueMe</div>"
        "<div style='margin-top:5px;color:#dbe7f7;font-size:13px;'>Prepare. Practise. Progress.</div></td></tr>"
        "<tr><td style='padding:32px;'>"
        f"<h1 style='margin:0 0 18px;color:#172b4d;font-size:25px;line-height:1.3;'>{heading}</h1>"
        f"{content}</td></tr>"
        "<tr><td style='padding:20px 32px;background:#f8fafd;border-top:1px solid #e8edf4;"
        "color:#6b778c;font-size:12px;line-height:1.6;'>QueMe – Your Virtual Interview Practice Platform.<br>"
        "This is an automated notification. Please do not reply to this email.</td></tr>"
        "</table></td></tr></table></body></html>"
    )


def password_reset_message(email, reset_url):
    message = EmailMessage()
    message["Subject"] = "Reset your QueMe password"
    message["To"] = email
    message.set_content(
        "A password reset was requested for your QueMe account.\n\n"
        "Use this link within 30 minutes to reset your password:\n"
        f"{reset_url}\n\n"
        "If you did not request a password reset, you can ignore this email."
    )
    safe_url = escape(reset_url, quote=True)
    content = (
        "<p style='margin:0 0 16px;font-size:15px;line-height:1.7;'>"
        "We received a request to reset the password for your QueMe account."
        " Use the button below within <strong>30 minutes</strong> to choose a new password.</p>"
        f"<table role='presentation' cellspacing='0' cellpadding='0' border='0' style='margin:24px 0;'>"
        f"<tr><td bgcolor='#315ee7' style='border-radius:7px;'>"
        f"<a href='{safe_url}' style='display:inline-block;padding:13px 22px;color:#ffffff;"
        "font-size:15px;font-weight:700;text-decoration:none;border-radius:7px;'>Reset Password</a>"
        "</td></tr></table>"
        f"<p style='margin:0 0 18px;color:#66758c;font-size:13px;line-height:1.6;'>"
        f"If the button does not work, copy this link into your browser:<br><a href='{safe_url}' "
        f"style='color:#315ee7;word-break:break-all;'>{safe_url}</a></p>"
        "<div style='padding:14px 16px;background:#f5f7fb;border:1px solid #e5eaf2;border-radius:8px;"
        "color:#52627a;font-size:13px;line-height:1.6;'>If you did not request this password reset, "
        "you can ignore this message. Your password will not change unless you use the link.</div>"
    )
    message.add_alternative(_branded_html("Reset Your Password", content), subtype="html")
    return message


def send_email(message):
    """Send a prepared message using the application's shared SMTP settings."""
    host = current_app.config.get("SMTP_HOST")
    sender = current_app.config.get("SMTP_FROM")
    if not host or not sender:
        raise RuntimeError("Email is not configured. Set SMTP_HOST and SMTP_FROM.")
    message["From"] = sender
    smtp_class = smtplib.SMTP_SSL if current_app.config.get("SMTP_USE_SSL") else smtplib.SMTP
    with smtp_class(host, current_app.config.get("SMTP_PORT", 587), timeout=10) as smtp:
        if not current_app.config.get("SMTP_USE_SSL"):
            smtp.starttls()
        username = current_app.config.get("SMTP_USERNAME")
        if username:
            smtp.login(username, current_app.config.get("SMTP_PASSWORD", ""))
        smtp.send_message(message)


def assignment_message(student, interview, dashboard_url):
    template = interview.template
    title = template.title if template else "Interview practice"
    expires = "the end of the assigned date"
    if interview.expires_at:
        local_expiry = interview.expires_at.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo("Asia/Kolkata"))
        expires = f"{local_expiry.strftime('%B')} {local_expiry.day}, {local_expiry.year} at {local_expiry.strftime('%I:%M %p')} IST"
    teacher_name = interview.teacher.full_name if interview.teacher else "Your teacher"
    assigned = interview.created_at
    if assigned:
        assigned_text = assigned.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo("Asia/Kolkata")).strftime("%B %d, %Y")
    else:
        assigned_text = "Not available"
    student_name = student.full_name or "there"
    title = title or "Interview practice"
    description = (template.description or "").strip() if template else ""
    message = EmailMessage()
    message["Subject"] = "New Interview Assignment – QueMe"
    message["To"] = student.email
    message.set_content(
        f"Hello {student_name},\n\nA new interview has been assigned to you. Get ready to test your knowledge, "
        f"strengthen your skills, and track your interview preparation progress.\n\n"
        f"Interview Topic: {title}\nAssigned By: {teacher_name}\nAssigned Date: {assigned_text}\n"
        f"Submission Deadline: {expires}\n"
        f"{description + chr(10) if description else ''}\n"
        "Make the most of this opportunity to practise, improve, and build your interview confidence.\n\n"
        f"Open your student dashboard: {dashboard_url}\n\n"
        "QueMe – Your Virtual Interview Practice Platform.\n"
        "This is an automated notification. Please do not reply to this email.\n"
        "Prepare. Practise. Progress.\n"
    )
    safe = lambda value: escape(str(value or ""), quote=True)
    details = (
        ("Interview Topic", title),
        ("Assigned By", teacher_name),
        ("Assigned Date", assigned_text),
    )
    rows = "".join(
        "<tr><td style='padding:12px 14px;border-bottom:1px solid #e9edf4;color:#68778e;"
        f"font-size:13px;width:38%;'>{safe(label)}</td><td style='padding:12px 14px;"
        f"border-bottom:1px solid #e9edf4;color:#24324a;font-size:14px;font-weight:600;'>{safe(value)}</td></tr>"
        for label, value in details
    )
    safe_description = f"<p style='margin:16px 0;color:#52627a;font-size:14px;line-height:1.7;'>{safe(description)}</p>" if description else ""
    content = (
        f"<p style='margin:0 0 8px;font-size:15px;'>Hello {safe(student_name)},</p>"
        "<p style='margin:0 0 22px;color:#52627a;font-size:14px;line-height:1.7;'>"
        "A new interview has been assigned to you. Get ready to test your knowledge, strengthen your skills, "
        "and track your interview preparation progress.</p>"
        "<table role='presentation' width='100%' cellspacing='0' cellpadding='0' border='0' "
        "style='border:1px solid #e4eaf2;border-radius:9px;border-collapse:separate;border-spacing:0;'>"
        f"{rows}</table>"
        f"{safe_description}"
        "<div style='margin:18px 0 22px;padding:15px 16px;background:#eef4ff;border:1px solid #d9e6ff;"
        "border-radius:8px;'><div style='margin-bottom:5px;color:#52627a;font-size:12px;"
        "font-weight:700;text-transform:uppercase;letter-spacing:.5px;'>Submission Deadline</div>"
        f"<div style='color:#234db8;font-size:16px;font-weight:700;'>{safe(expires)}</div></div>"
        "<p style='margin:0 0 20px;color:#52627a;font-size:14px;line-height:1.7;'>"
        "Make the most of this opportunity to practise, improve, and build your interview confidence.</p>"
        "<table role='presentation' cellspacing='0' cellpadding='0' border='0'><tr><td bgcolor='#315ee7' "
        "style='border-radius:7px;'><a href='" + safe(dashboard_url) + "' "
        "style='display:inline-block;padding:13px 20px;color:#ffffff;font-size:14px;font-weight:700;"
        "text-decoration:none;border-radius:7px;'>Open Student Dashboard</a></td></tr></table>"
    )
    message.add_alternative(_branded_html("You've Got a New Interview Assignment!", content), subtype="html")
    return message
