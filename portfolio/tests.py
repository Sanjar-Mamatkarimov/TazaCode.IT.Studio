import io
import json
import os
import urllib.error
from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import translation
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from bot.notify import send_lead_notification
from .models import Advantage, Lead


class TelegramNotificationTests(SimpleTestCase):
    @patch("bot.notify.urllib.request.urlopen")
    @patch.dict(
        os.environ,
        {
            "TELEGRAM_BOT_TOKEN": "",
            "TG_BOT_TOKEN": "test-token",
            "TELEGRAM_CHAT_ID": "",
            "TG_NOTIFY_CHAT_ID": "test-chat, test-chat-2",
        },
    )
    def test_uses_project_environment_names_and_sends_notification(self, urlopen):
        response = MagicMock()
        response.read.return_value = b'{"ok": true}'
        urlopen.return_value.__enter__.return_value = response

        send_lead_notification("User <name>", "@user", "Bot", "Task")

        self.assertEqual(urlopen.call_count, 2)
        requests = [call.args[0] for call in urlopen.call_args_list]
        payloads = [json.loads(request.data) for request in requests]
        self.assertEqual([payload["chat_id"] for payload in payloads], ["test-chat", "test-chat-2"])
        self.assertIn("User &lt;name&gt;", payloads[0]["text"])
        self.assertIn("test-token", requests[0].full_url)

    @patch("bot.notify.urllib.request.urlopen")
    @patch.dict(
        os.environ,
        {
            "TELEGRAM_BOT_TOKEN": "",
            "TG_BOT_TOKEN": "test-token",
            "TELEGRAM_CHAT_ID": "",
            "TG_NOTIFY_CHAT_ID": "test-chat",
        },
    )
    def test_raises_when_telegram_rejects_notification(self, urlopen):
        response = MagicMock()
        response.read.return_value = b'{"ok": false, "description": "Bad Request"}'
        urlopen.return_value.__enter__.return_value = response

        with self.assertRaisesRegex(RuntimeError, "recipient 1: Bad Request"):
            send_lead_notification("User", "@user", "Bot")

    @patch("bot.notify.urllib.request.urlopen")
    @patch.dict(
        os.environ,
        {
            "TELEGRAM_BOT_TOKEN": "",
            "TG_BOT_TOKEN": "test-token",
            "TELEGRAM_CHAT_ID": "",
            "TG_NOTIFY_CHAT_ID": "first-chat, second-chat",
        },
    )
    def test_attempts_every_recipient_when_one_chat_rejects_notification(self, urlopen):
        rejected = urllib.error.HTTPError(
            "https://api.telegram.org",
            403,
            "Forbidden",
            None,
            io.BytesIO(
                b'{"ok": false, "description": "Forbidden: bot was blocked by the user"}'
            ),
        )
        second_response = MagicMock()
        second_response.read.return_value = b'{"ok": true}'
        second_context = MagicMock()
        second_context.__enter__.return_value = second_response
        urlopen.side_effect = [rejected, second_context]

        with self.assertRaisesRegex(
            RuntimeError, "recipient 1: Forbidden: bot was blocked by the user"
        ):
            send_lead_notification("User", "@user", "Bot")

        self.assertEqual(urlopen.call_count, 2)


class LeadCreateTests(APITestCase):
    @patch("portfolio.views.send_lead_notification")
    def test_authenticated_session_does_not_require_csrf_token(self, send_notification):
        user = get_user_model().objects.create_user(username="admin", password="secret")
        client = APIClient(enforce_csrf_checks=True)
        self.assertTrue(client.login(username=user.username, password="secret"))

        response = client.post(
            reverse("lead-create"),
            {
                "name": "Sanzhar",
                "contact": "@sanzhar",
                "project_type": "bot",
                "message": "",
                "lang": "ru",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Lead.objects.count(), 1)
        send_notification.assert_called_once()

    @patch("portfolio.views.send_lead_notification")
    def test_lead_is_saved_and_notification_is_sent(self, send_notification):
        response = self.client.post(
            reverse("lead-create"),
            {
                "name": "Sanzhar",
                "contact": "@sanzhar",
                "project_type": "bot",
                "message": "Нужен Telegram-бот",
                "lang": "ru",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data["telegram"])
        lead = Lead.objects.get()
        self.assertEqual(lead.name, "Sanzhar")
        send_notification.assert_called_once_with(
            name="Sanzhar",
            contact="@sanzhar",
            service="Telegram-бот",
            message="Нужен Telegram-бот",
        )

    @patch("portfolio.views.send_lead_notification", side_effect=RuntimeError("Telegram unavailable"))
    def test_lead_is_saved_when_notification_fails(self, send_notification):
        response = self.client.post(
            reverse("lead-create"),
            {
                "name": "Test",
                "contact": "996555000000",
                "project_type": "site",
                "message": "",
                "lang": "ru",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(response.data["telegram"])
        self.assertEqual(Lead.objects.count(), 1)


class LandingLanguageTests(APITestCase):
    def test_requested_language_is_scoped_to_landing_response(self):
        advantage = Advantage.objects.create(title="По умолчанию", description="Описание")
        advantage.title_en = "English title"
        advantage.description_en = "English description"
        advantage.save()
        translation.activate("ru")

        response = self.client.get(
            reverse("landing-data"),
            {"lang": "en"},
            HTTP_ACCEPT_LANGUAGE="ru",
        )

        self.assertEqual(response.data["lang"], "en")
        self.assertEqual(response.data["advantages"][0]["title"], "English title")
        self.assertEqual(response.data["advantages"][0]["description"], "English description")
        self.assertEqual(translation.get_language(), "ru")
