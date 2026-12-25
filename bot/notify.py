import json
import os
import urllib.request
import uuid
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ["8785968812:AAF9ahgj0o9cJldXZe6x5s6ypIdKwW4X0Rs"]
CHAT_ID = os.environ["8436370827"]


def send_lead_notification(name: str, contact: str, service: str, message: str = "") -> str:
    lead_id = uuid.uuid4().hex[:8]
    text = (
        f"<b>Новая заявка #{lead_id}</b>\n"
        f"<b>Имя:</b> {name}\n"
        f"<b>Контакт:</b> {contact}\n"
        f"<b>Направление:</b> {service}\n"
        f"<b>Задача:</b> {message or '—'}"
    )
    payload = {
        "chat_id": CHAT_ID,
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
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        resp.read()
    return lead_id