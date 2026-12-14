"""Minimal Telegram Bot API client. Token and chat id come from the environment (see .env.example)."""
import json, os, urllib.request


def _env(name):
    v = os.environ.get(name)
    if not v:
        raise SystemExit(f"{name} is not set (see .env.example)")
    return v


def call(method, **data):
    url = f"https://api.telegram.org/bot{_env('TELEGRAM_BOT_TOKEN')}/{method}"
    req = urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=40))


def send(text, buttons=None):
    msg = {"chat_id": _env("TELEGRAM_CHAT_ID"), "text": text[:4000], "disable_web_page_preview": True}
    if buttons:
        msg["reply_markup"] = {"inline_keyboard": buttons}
    return call("sendMessage", **msg)
