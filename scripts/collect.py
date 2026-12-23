"""Raccolta offerte: feed "radar" (titolo + link alla fonte) e prodotti manuali (link affiliato Amazon).

Con la variabile d'ambiente MODE=kids usa config_kids.json, deals_kids.csv, data/kids/ e docs/bambini/.
"""
import csv
import hashlib
import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; OfferteBot/1.0)"

MODE = os.environ.get("MODE", "").strip().lower()
KIDS = MODE == "kids"
CONFIG_FILE = "config_kids.json" if KIDS else "config.json"
DEALS_FILE = "deals_kids.csv" if KIDS else "deals.csv"
DATA_DIR = os.path.join(ROOT, "data", "kids") if KIDS else os.path.join(ROOT, "data")
SITE_DIR = os.path.join(ROOT, "docs", "bambini") if KIDS else os.path.join(ROOT, "docs")

def load_config():
    with open(os.path.join(ROOT, CONFIG_FILE), encoding="utf-8") as f:
        return json.load(f)

def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

def strip_tags(text):
    return html.unescape(re.sub(r"<[^>]+>", " ", text or "")).strip()

def parse_date(s):
    if not s:
        return datetime.now(timezone.utc)
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return datetime.now(timezone.utc)
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

def fetch_feed(feed):
    req = urllib.request.Request(feed["url"], headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    items = []
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"):
            continue
        d = {}
        for ch in it:
            t = ch.tag.split("}")[-1]
            if t == "link":
                d["link"] = ch.get("href") or (ch.text or "").strip()
            elif t in ("title", "description", "summary", "pubDate", "published", "updated"):
                d.setdefault(t, ch.text or "")
        if not d.get("title") or not d.get("link"):
            continue
        items.append({
            "title": strip_tags(d["title"]),
            "summary": strip_tags(d.get("description") or d.get("summary")),
            "link": d["link"],
            "date": parse_date(d.get("pubDate") or d.get("published") or d.get("updated")),
            "source": feed["name"],
        })
    return items

def classify(text, niches):
    t = text.lower()
    found = []
    for key, n in niches.items():
        for kw in n["keywords"]:
            # parola intera per le keyword corte, per evitare falsi positivi (es. "ram" in "programma")
            pat = r"\b" + re.escape(kw) + (r"\b" if len(kw) <= 4 else "")
            if re.search(pat, t):
                found.append(key)
                break
    return found

def radar_items(cfg):
    out = []
    deal_words = [w.lower() for w in cfg["deal_words"]]
    for feed in cfg["feeds"]:
        try:
            items = fetch_feed(feed)
        except Exception as e: # una fonte non raggiungibile non deve fermare tutto
            print(f"[avviso] feed {feed['name']}: {e}", file=sys.stderr)
            continue
        for it in items:
            title_l = it["title"].lower()
            if not any(w in title_l for w in deal_words):
                continue
            text_l = (it["title"] + " " + it["summary"]).lower()
            if any(w in text_l for w in cfg.get("exclude_words", [])):
                continue
            niches = classify(it["title"] + " " + it["summary"], cfg["niches"])
            if not niches:
                continue
            out.append({
                "id": "radar:" + hashlib.sha1(it["link"].encode()).hexdigest()[:16],
                "kind": "radar",
                "niche": niches[0],
                "title": it["title"],
                "url": it["link"],
                "source": it["source"],
                "date": it["date"].isoformat(),
            })
    out.sort(key=lambda x: x["date"], reverse=True)
    return out

def affiliate_url(asin, cfg):
    tag = os.environ.get("AMAZON_TAG", "").strip()
    url = f"https://{cfg['amazon_domain']}/dp/{asin}"
    return f"{url}?tag={tag}" if tag else url

def manual_items(cfg):
    path = os.path.join(ROOT, DEALS_FILE)
    out = []
    if not os.path.exists(path):
        return out
    default_niche = next(iter(cfg["niches"]))
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            asin = (row.get("asin") or "").strip().upper()
            if not re.fullmatch(r"[A-Z0-9]{10}", asin):
                continue
            niche = (row.get("niche") or "").strip()
            if niche not in cfg["niches"]:
                niche = default_niche
            out.append({
                "id": "asin:" + asin,
                "kind": "amazon",
                "niche": niche,
                "title": (row.get("title") or asin).strip(),
                "note": (row.get("note") or "").strip(),
                "url": affiliate_url(asin, cfg),
                "source": "Amazon",
                "date": datetime.now(timezone.utc).isoformat(),
            })
    return out
