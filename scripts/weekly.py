"""Riepilogo settimanale: pubblica su Telegram le offerte migliori degli ultimi 7 giorni."""
import html
import os
from datetime import datetime, timedelta, timezone

from collect import ROOT, load_config, load_json
from telegram_post import DISCLOSURE, send

MAX_ITEMS = 7


def parse(iso):
    try:
        d = datetime.fromisoformat(iso)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def build_message(items, cfg):
    lines = ["🗓️ <b>Le offerte della settimana</b>", ""]
    has_amazon = False
    for it in items:
        emoji = cfg["niches"].get(it["niche"], {}).get("emoji", "•")
        title = html.escape(it["title"])
        url = html.escape(it["url"], quote=True)
        lines.append(f"{emoji} <a href=\"{url}\">{title}</a>")
        has_amazon = has_amazon or it["kind"] == "amazon"
    lines.append("")
    lines.append("Ti è piaciuto? Inoltra il canale a un amico: " + cfg["telegram_channel_url"])
    if has_amazon:
        lines.append("")
        lines.append(f"<i>{DISCLOSURE}</i>")
    return "\n".join(lines)


def main():
    cfg = load_config()
    items = load_json(os.path.join(ROOT, "data", "site_items.json"), [])
    limit = datetime.now(timezone.utc) - timedelta(days=7)
    recent = []
    for it in items:
        d = parse(it.get("date", ""))
        if d and d >= limit:
            recent.append(it)
    # prima i prodotti Amazon (portano guadagno), poi le segnalazioni dalle fonti
    recent.sort(key=lambda x: x["date"], reverse=True)
    recent.sort(key=lambda x: x["kind"] != "amazon")
    chosen = recent[:MAX_ITEMS]
    if len(chosen) < 3:
        print(f"solo {len(chosen)} offerte negli ultimi 7 giorni: riepilogo non pubblicato")
        return
    send(build_message(chosen, cfg))
    print(f"riepilogo pubblicato con {len(chosen)} offerte")


if __name__ == "__main__":
    main()
