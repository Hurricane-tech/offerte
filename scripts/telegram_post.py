"""Pubblicazione su Telegram. Senza token fa solo un'anteprima (dry-run)."""
import html
import json
import os
import urllib.parse
import urllib.request

DISCLOSURE = "Link affiliati: in qualità di Affiliato Amazon ricevo un guadagno dagli acquisti idonei."

def format_message(item, cfg):
    n = cfg["niches"].get(item["niche"], {})
    tag = f"{n.get('emoji', '')} #{item['niche'].replace('-', '_')} #{cfg.get('hashtag', 'HurricaneTech')}".strip()
    title = html.escape(item["title"])
    url = html.escape(item["url"], quote=True)
    if item["kind"] == "amazon":
        note = f"\n{html.escape(item['note'])}" if item.get("note") else ""
        return f"🔥 <b>{title}</b>{note}\n\n👉 <a href=\"{url}\">Vedi su Amazon</a>\n\n{tag}\n<i>{DISCLOSURE}</i>"
    src = html.escape(item["source"])
    return f"📰 <b>{title}</b>\n\nFonte: {src}\n👉 <a href=\"{url}\">Leggi l'offerta</a>\n\n{tag}"

def send(text):
    token = os.environ.get("TELEGRAM_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT", "").strip()
    if not token or not chat:
        print("--- anteprima (nessun token Telegram impostato) ---\n" + text + "\n")
        return False
    data = urllib.parse.urlencode({
        "chat_id": chat,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "false",
    }).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r).get("ok", False)
