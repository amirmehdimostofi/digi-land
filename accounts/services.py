"""OTP generation and verification — SMS provider can replace print_otp later."""

from __future__ import annotations

import logging
import random
import sys
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from phonenumber_field.phonenumber import PhoneNumber
from phonenumber_field.validators import validate_international_phonenumber

from .models import OTPCode

logger = logging.getLogger(__name__)


class OTPError(Exception):
    """Base OTP error with a user-facing message code."""

    code = "otp_error"

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class OTPExpiredError(OTPError):
    code = "otp_expired"


class OTPInvalidError(OTPError):
    code = "otp_invalid"


class OTPCooldownError(OTPError):
    code = "otp_cooldown"


def normalize_phone(raw: str) -> PhoneNumber:
    phone = PhoneNumber.from_string(raw)
    validate_international_phonenumber(phone)
    if not phone.is_valid():
        raise ValueError("Invalid phone number")
    return phone


def _generate_code() -> str:
    length = getattr(settings, "OTP_LENGTH", 5)
    upper = 10**length
    lower = 10 ** (length - 1)
    return str(random.randint(lower, upper - 1))


def print_otp(phone: PhoneNumber, code: str, *, reused: bool = False) -> None:
    """Temporary delivery channel — replace with SMS gateway later."""
    status = "ACTIVE (already sent)" if reused else "NEW"
    lines = [
        "",
        "=" * 48,
        f"[Digi Land OTP] {status}",
        f"phone = {phone}",
        f"code  = {code}",
        f"Valid for {getattr(settings, 'OTP_EXPIRY_SECONDS', 120)} seconds",
        "=" * 48,
        "",
    ]
    message = "\n".join(lines)
    # Write to both streams so it shows in typical runserver terminals.
    print(message, file=sys.stdout, flush=True)
    print(message, file=sys.stderr, flush=True)
    logger.warning("Digi Land OTP %s phone=%s code=%s", status, phone, code)


def get_active_otp(phone: PhoneNumber) -> OTPCode | None:
    return (
        OTPCode.objects.filter(phone=phone, is_used=False, expires_at__gt=timezone.now())
        .order_by("-created_at")
        .first()
    )


def request_otp(phone: PhoneNumber) -> OTPCode:
    """Create a new OTP only when no active (non-expired) code exists."""
    active = get_active_otp(phone)
    if active:
        print_otp(phone, active.code, reused=True)
        remaining = int((active.expires_at - timezone.now()).total_seconds())
        error = OTPCooldownError(
            f"A code was already sent. Please wait {max(remaining, 1)} seconds until it expires."
        )
        error.active_code = active.code
        raise error

    expiry = timezone.now() + timedelta(seconds=getattr(settings, "OTP_EXPIRY_SECONDS", 120))
    code = _generate_code()
    otp = OTPCode.objects.create(phone=phone, code=code, expires_at=expiry)
    print_otp(phone, code)
    return otp


def verify_otp(phone: PhoneNumber, code: str) -> OTPCode:
    latest = (
        OTPCode.objects.filter(phone=phone, is_used=False)
        .order_by("-created_at")
        .first()
    )
    if latest is None:
        raise OTPInvalidError("No verification code was requested for this number.")
    if latest.is_expired:
        raise OTPExpiredError("This code has expired. Please request a new one.")
    if latest.code != code.strip():
        raise OTPInvalidError("The code you entered is incorrect.")
    latest.is_used = True
    latest.save(update_fields=["is_used"])
    return latest
