from unittest.mock import MagicMock, patch

import requests
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import normalize_phone
from .models import SMSLog

URL = reverse("index")
GOOD = {"phone": "09171234567", "message": "Hello from Django"}


def fake_response(status=200, body=None):
    r = MagicMock()
    r.status_code = status
    r.json.return_value = body if body is not None else {"data": {"smsBatchId": "batch123", "recipientCount": 1}}
    return r


@override_settings(TEXTBEE_API_KEY="test-key")
class SendSMSTests(TestCase):
    @patch("sms_app.services.requests.post")
    def test_valid_submission_calls_provider_and_logs(self, post):
        post.return_value = fake_response()
        resp = self.client.post(URL, GOOD, follow=True)
        _, kwargs = post.call_args
        self.assertEqual(kwargs["json"], {"recipients": ["+639171234567"], "message": "Hello from Django"})
        self.assertEqual(kwargs["headers"], {"x-api-key": "test-key"})
        self.assertContains(resp, "does not confirm that it was delivered")
        self.assertEqual(SMSLog.objects.get().status, "submitted")

    @patch("sms_app.services.requests.post")
    def test_empty_phone_rejected_without_calling_provider(self, post):
        resp = self.client.post(URL, {"phone": "", "message": "Hi"})
        self.assertContains(resp, "Please enter the recipient")
        post.assert_not_called()

    @patch("sms_app.services.requests.post")
    def test_empty_message_rejected(self, post):
        resp = self.client.post(URL, {"phone": "09171234567", "message": "   "})
        self.assertContains(resp, "The message cannot be empty")
        post.assert_not_called()

    @patch("sms_app.services.requests.post")
    def test_invalid_phone_rejected(self, post):
        resp = self.client.post(URL, {"phone": "12345", "message": "Hi"})
        self.assertContains(resp, "valid mobile number")
        post.assert_not_called()

    @patch("sms_app.services.requests.post")
    def test_provider_rejects_api_key(self, post):
        post.return_value = fake_response(401)
        resp = self.client.post(URL, GOOD)
        self.assertContains(resp, "rejected the API key")
        self.assertNotContains(resp, "test-key")
        self.assertEqual(SMSLog.objects.get().status, "failed")

    @patch("sms_app.services.requests.post")
    def test_provider_rejects_message(self, post):
        post.return_value = fake_response(400)
        resp = self.client.post(URL, GOOD)
        self.assertContains(resp, "rejected the message")

    @patch("sms_app.services.requests.post", side_effect=requests.Timeout)
    def test_timeout(self, post):
        resp = self.client.post(URL, GOOD)
        self.assertContains(resp, "took too long")

    @patch("sms_app.services.requests.post", side_effect=requests.ConnectionError)
    def test_network_error(self, post):
        resp = self.client.post(URL, GOOD)
        self.assertContains(resp, "Could not reach")


class ConfigAndHelpersTests(TestCase):
    @override_settings(TEXTBEE_API_KEY="")
    @patch("sms_app.services.requests.post")
    def test_missing_api_key(self, post):
        resp = self.client.post(URL, GOOD)
        self.assertContains(resp, "not configured")
        post.assert_not_called()

    def test_normalize_phone_formats(self):
        for raw in ("09171234567", "639171234567", "+639171234567", "0917 123 4567", "0917-123-4567"):
            self.assertEqual(normalize_phone(raw), "+639171234567")
        self.assertEqual(normalize_phone("+12015550123"), "+12015550123")
        with self.assertRaises(ValueError):
            normalize_phone("abc")

    def test_csrf_enforced(self):
        from django.test import Client
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(c.post(URL, GOOD).status_code, 403)
