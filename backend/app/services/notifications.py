import logging
import smtplib
from decimal import Decimal, InvalidOperation
from email.message import EmailMessage
from typing import Any

from app.core.config import settings
from app.models import ContactRequest, Order, Restaurant

logger = logging.getLogger("restaurantai.notifications")


def notify_new_order(restaurant: Restaurant, order: Order) -> bool:
    subject = f"New order for {restaurant.name}"
    body = "\n".join(
        [
            f"Restaurant: {restaurant.name}",
            "Type: New public order",
            f"Customer name: {order.customer_name}",
            f"Customer email: {order.customer_email or '-'}",
            f"Customer phone: {order.customer_phone or '-'}",
            f"Order mode: {order.order_type}",
            f"Public order ID: {order.public_id}",
            f"Total: {format_price(order.total)}",
            admin_hint("orders", restaurant.id),
        ]
    )
    return send_notification("order", subject, body)


def notify_new_contact_request(restaurant: Restaurant, request: ContactRequest) -> bool:
    subject = f"New reservation request for {restaurant.name}"
    body = "\n".join(
        [
            f"Restaurant: {restaurant.name}",
            "Type: New reservation/contact request",
            f"Customer name: {request.name}",
            f"Customer email: {request.email or '-'}",
            f"Customer phone: {request.phone or '-'}",
            f"Requested date/time: {request.requested_at or '-'}",
            f"Party size: {request.party_size or '-'}",
            f"Message: {request.message or '-'}",
            admin_hint("reservations", restaurant.id),
        ]
    )
    return send_notification("reservation", subject, body)


def send_test_notification(
    requested_by_email: str,
    requested_by_name: str = "",
    config: Any = settings,
) -> dict[str, object]:
    missing = missing_notification_config(config)
    if missing:
        logger.info(
            "Skipping notification test email: missing %s.",
            ", ".join(missing),
        )
        return {
            "sent": False,
            "status": "missing_config",
            "missing_config": missing,
            "message": "Email alerts are not fully configured. Add the missing settings before sending a test email.",
        }

    subject = "RestaurantAI notification test"
    body = "\n".join(
        [
            "RestaurantAI notification test",
            "Type: Manual notification test",
            f"Requested by: {format_requester(requested_by_email, requested_by_name)}",
            "Purpose: Verify that new order and reservation alerts reach the configured inbox.",
            admin_dashboard_hint(config),
        ]
    )

    try:
        send_email(config, subject, body)
    except Exception:
        logger.error(
            "Failed to send notification test email. Check SMTP credentials, network access, and provider logs."
        )
        return {
            "sent": False,
            "status": "send_failed",
            "missing_config": [],
            "message": "Test email could not be sent. Check SMTP credentials, network access, and backend logs.",
        }

    logger.info("Sent notification test email.")
    return {
        "sent": True,
        "status": "sent",
        "missing_config": [],
        "message": "Test email sent to the configured notification inbox.",
    }


def send_notification(kind: str, subject: str, body: str, config: Any = settings) -> bool:
    missing = missing_notification_config(config)
    if missing:
        logger.info(
            "Skipping %s email notification: missing %s.",
            kind,
            ", ".join(missing),
        )
        return False

    try:
        send_email(config, subject, body)
    except Exception:
        logger.exception("Failed to send %s email notification.", kind)
        return False

    logger.info("Sent %s email notification.", kind)
    return True


def missing_notification_config(config: Any) -> list[str]:
    required_values = {
        "SMTP_HOST": getattr(config, "smtp_host", ""),
        "SMTP_FROM_EMAIL": getattr(config, "smtp_from_email", ""),
        "NOTIFICATION_TO_EMAIL": getattr(config, "notification_to_email", ""),
    }
    return [name for name, value in required_values.items() if not clean(value)]


def send_email(config: Any, subject: str, body: str) -> None:
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = clean(getattr(config, "smtp_from_email", ""))
    message["To"] = clean(getattr(config, "notification_to_email", ""))
    message.set_content(body)

    host = clean(getattr(config, "smtp_host", ""))
    port = int(getattr(config, "smtp_port", 587) or 587)
    username = clean(getattr(config, "smtp_username", ""))
    password = clean(getattr(config, "smtp_password", ""))
    use_tls = bool(getattr(config, "smtp_use_tls", True))

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=10) as smtp:
            login_if_configured(smtp, username, password)
            smtp.send_message(message)
        return

    with smtplib.SMTP(host, port, timeout=10) as smtp:
        if use_tls:
            smtp.starttls()
        login_if_configured(smtp, username, password)
        smtp.send_message(message)


def login_if_configured(smtp: smtplib.SMTP, username: str, password: str) -> None:
    if username and password:
        smtp.login(username, password)


def admin_hint(section: str, restaurant_id: int) -> str:
    base_url = clean(settings.admin_base_url).rstrip("/")
    if not base_url:
        return "Admin: Open the RestaurantAI admin dashboard to review this request."
    return f"Admin: {base_url}/admin/restaurants/{restaurant_id}/{section}"


def admin_dashboard_hint(config: Any = settings) -> str:
    base_url = clean(getattr(config, "admin_base_url", "")).rstrip("/")
    if not base_url:
        return "Admin: Open the RestaurantAI admin dashboard to review notification settings."
    return f"Admin: {base_url}/admin/dashboard"


def format_requester(email: str, name: str = "") -> str:
    clean_email = clean(email)
    clean_name = clean(name)
    if clean_name and clean_email:
        return f"{clean_name} <{clean_email}>"
    return clean_email or clean_name or "RestaurantAI admin user"


def format_price(value: object) -> str:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return str(value)
    return f"EUR {amount:.2f}"


def clean(value: object) -> str:
    return str(value or "").strip()
