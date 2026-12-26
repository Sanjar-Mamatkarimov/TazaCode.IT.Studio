import html
import json
import os
import urllib.error
import urllib.request
import uuid
from dotenv import load_dotenv

load_dotenv()


def _telegram_credentials() -> tuple[str, tuple[str, ...]]:
    bot_token = (
        os.getenv("TELEGRAM_BOT_TOKEN")
        or os.getenv("TG_BOT_TOKEN")
        or os.getenv("BOT_TOKEN")
    )
    chat_ids = tuple(
        chat_id.strip()
        for chat_id in (
            os.getenv("TELEGRAM_CHAT_ID")
            or os.getenv("TG_NOTIFY_CHAT_ID")
            or os.getenv("TG_ADMIN_CHAT_IDS", "")
        ).split(",")
        if chat_id.strip()
    )
    if not bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN or TG_BOT_TOKEN is not configured")
    if not chat_ids:
        raise RuntimeError("TELEGRAM_CHAT_ID or TG_NOTIFY_CHAT_ID is not configured")
    return bot_token, chat_ids


def send_lead_notification(name: str, contact: str, service: str, message: str = "") -> str:
    bot_token, chat_ids = _telegram_credentials()
    lead_id = uuid.uuid4().hex[:8]
    text = (
        f"<b>Новая заявка #{lead_id}</b>\n"
        f"<b>Имя:</b> {html.escape(name)}\n"
        f"<b>Контакт:</b> {html.escape(contact)}\n"
        f"<b>Направление:</b> {html.escape(service)}\n"
        f"<b>Задача:</b> {html.escape(message or '—')}"
    )
    failures = []
    for index, chat_id in enumerate(chat_ids, start=1):
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {"text": "В работе", "callback_data": f"lead:{lead_id}:work"},
                        {"text": "Закрыта", "callback_data": f"lead:{lead_id}:done"},
                    ]
                ]
            },
        }
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            try:
                result = json.loads(error.read().decode("utf-8"))
                description = result.get("description", f"HTTP {error.code}")
            except (UnicodeDecodeError, json.JSONDecodeError):
                description = f"HTTP {error.code}"
            failures.append(f"recipient {index}: {description}")
            continue
        except (urllib.error.URLError, TimeoutError) as error:
            failures.append(f"recipient {index}: {getattr(error, 'reason', error)}")
            continue
        if not result.get("ok"):
            failures.append(
                f"recipient {index}: {result.get('description', 'unknown Telegram API error')}"
            )
    if failures:
        raise RuntimeError("Telegram delivery failed: " + "; ".join(failures))
    return lead_id