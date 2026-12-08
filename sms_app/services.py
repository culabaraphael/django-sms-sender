"""Talks to the SMS provider (TextBee). Views never call requests directly."""
import requests
from django.conf import settings


class SMSError(Exception):
    """Base class. The message is safe to show to the user."""


class MissingCredentials(SMSError):
    pass


class ProviderError(SMSError):
    pass


def send_sms(phone, message):
    """Submit one SMS to TextBee. Returns the batch id on success.

    A successful return means the provider ACCEPTED the request.
    It does not mean the message was delivered.
    """
    if not settings.TEXTBEE_API_KEY:
        raise MissingCredentials("SMS service is not configured. Ask the administrator to set the API key.")

    payload = {"recipients": [phone], "message": message}
    if settings.TEXTBEE_DEVICE_ID:
        payload["deviceId"] = settings.TEXTBEE_DEVICE_ID

    try:
        response = requests.post(
            f"{settings.TEXTBEE_BASE_URL}/gateway/send-sms",
            json=payload,
            headers={"x-api-key": settings.TEXTBEE_API_KEY},
            timeout=settings.SMS_TIMEOUT_SECONDS,
        )
    except requests.Timeout:
        raise ProviderError("The SMS provider took too long to respond. Please try again.")
    except requests.ConnectionError:
        raise ProviderError("Could not reach the SMS provider. Check your internet connection.")
    except requests.RequestException:
        raise ProviderError("Something went wrong while contacting the SMS provider.")

    if response.status_code in (401, 403):
        raise MissingCredentials("The SMS provider rejected the API key. Check the credentials.")
    if response.status_code == 429:
        raise ProviderError("Sending limit reached. Try again later.")
    if response.status_code >= 400:
        raise ProviderError(f"The SMS provider rejected the message (error {response.status_code}).")

    try:
        data = response.json().get("data", {})
    except ValueError:
        data = {}
    return data.get("smsBatchId", "")
