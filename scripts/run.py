"""Esecuzione giornaliera: raccoglie, pubblica su Telegram, aggiorna lo storico e rigenera il sito."""
import os

import build_site
from collect import ROOT, load_config, load_json, manual_items, radar_items, save_json
from telegram_post import format_message, send

STATE = os.path.join(ROOT, "data", "posted.json")
SITE = os.path.join(ROOT, "data", "site_items.json")


def main():
    cfg = load_config()
    posted = set(load_json(STATE, []))
    site_items = load_json(SITE, [])

    new = [i for i in manual_items(cfg) if i["id"] not in posted]
    new += [i for i in radar_items(cfg) if i["id"] not in posted][: cfg["max_radar_posts_per_run"]]
    print(f"nuove offerte da pubblicare: {len(new)}")

    for item in new:
        try:
            send(format_message(item, cfg))
        except Exception as e:
            print(f"[errore] Telegram per {item['id']}: {e}")
            continue  # non segnarla come pubblicata: ci riprova al prossimo giro
        posted.add(item["id"])
        site_items.insert(0, item)

    site_items = site_items[: cfg["max_site_items"]]
    save_json(STATE, sorted(posted))
    save_json(SITE, site_items)
    build_site.build()


if __name__ == "__main__":
    main()
