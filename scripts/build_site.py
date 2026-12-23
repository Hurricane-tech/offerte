"""Genera il sito statico per GitHub Pages (docs/index.html, oppure docs/bambini/index.html con MODE=kids)."""
import html
import os
from datetime import datetime

from collect import DATA_DIR, SITE_DIR, load_config, load_json

DISCLOSURE = "In qualità di Affiliato Amazon ricevo un guadagno dagli acquisti idonei. I link alle offerte Amazon sono link affiliati: per te il prezzo non cambia."

def fmt_date(iso):
    try:
        return datetime.fromisoformat(iso).strftime("%d/%m/%Y")
    except ValueError:
        return ""

def build():
    cfg = load_config()
    items = load_json(os.path.join(DATA_DIR, "site_items.json"), [])
    niches = cfg["niches"]
    acc = cfg.get("accent", "#4f9dff")

    chips = ['<button class="chip on" data-n="all">Tutte</button>'] + [
        f'<button class="chip" data-n="{k}">{n["emoji"]} {html.escape(n["label"])}</button>' for k, n in niches.items()
    ]

    cards = []
    for it in items[: cfg["max_site_items"]]:
        n = niches.get(it["niche"], {})
        amazon = it["kind"] == "amazon"
        rel = "sponsored nofollow noopener" if amazon else "nofollow noopener"
        note = f'<p class="note">{html.escape(it["note"])}</p>' if it.get("note") else ""
        label = "Vedi su Amazon" if amazon else "Leggi l'offerta"
        cards.append(
            f'<article class="card" data-n="{it["niche"]}">'
            f'<div class="meta">{n.get("emoji", "")} {html.escape(n.get("label", ""))} · {fmt_date(it["date"])} · {html.escape(it["source"])}</div>'
            f'<h2>{html.escape(it["title"])}</h2>{note}'
            f'<a class="btn" href="{html.escape(it["url"], quote=True)}" rel="{rel}" target="_blank">{label} →</a>'
            f"</article>"
        )
    if not cards:
        cards.append('<p class="empty">Nessuna offerta ancora: torna presto.</p>')

    page = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(cfg["site_title"])}</title>
<meta name="description" content="{html.escape(cfg["site_tagline"])}">
<style>
:root{{--bg:#0f1115;--card:#181b22;--txt:#e8eaee;--mut:#8b93a3;--acc:{acc};--brd:#262b36}}
@media(prefers-color-scheme:light){{:root{{--bg:#f6f7f9;--card:#fff;--txt:#14161a;--mut:#5d6575;--acc:{acc};--brd:#e1e4ea}}}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--txt)}}
.wrap{{max-width:760px;margin:0 auto;padding:20px 16px 60px}}
h1{{font-size:1.6rem;margin:.2em 0}}.tag{{color:var(--mut);margin:0 0 14px}}
.tg{{display:inline-block;background:var(--acc);color:#fff;text-decoration:none;padding:9px 16px;border-radius:999px;font-weight:600;margin-bottom:18px}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}}
.chip{{border:1px solid var(--brd);background:var(--card);color:var(--txt);padding:6px 12px;border-radius:999px;font:inherit;font-size:.9rem;cursor:pointer}}
.chip.on{{background:var(--acc);border-color:var(--acc);color:#fff}}
.card{{background:var(--card);border:1px solid var(--brd);border-radius:12px;padding:14px 16px;margin-bottom:12px}}
.card h2{{font-size:1.05rem;margin:.3em 0 .5em}}.meta{{color:var(--mut);font-size:.82rem}}.note{{margin:.2em 0 .7em;color:var(--mut)}}
.btn{{color:var(--acc);font-weight:600;text-decoration:none}}.btn:hover{{text-decoration:underline}}
.empty,footer{{color:var(--mut);font-size:.85rem}}footer{{margin-top:30px;border-top:1px solid var(--brd);padding-top:14px}}
</style>
</head>
<body><div class="wrap">
<h1>{html.escape(cfg["site_title"])}</h1>
<p class="tag">{html.escape(cfg["site_tagline"])}</p>
<a class="tg" href="{html.escape(cfg["telegram_channel_url"], quote=True)}" rel="noopener">📲 Iscriviti al canale Telegram</a>
<div class="chips">{"".join(chips)}</div>
<main id="list">{"".join(cards)}</main>
<footer>{DISCLOSURE}<br>Le offerte "da fonte" rimandano all'articolo originale della testata indicata. Prezzi e disponibilità possono cambiare: verifica sempre sul sito del venditore.</footer>
</div>
<script>
document.querySelectorAll('.chip').forEach(function(b){{b.onclick=function(){{
 document.querySelectorAll('.chip').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');
 var n=b.dataset.n;document.querySelectorAll('.card').forEach(function(c){{c.style.display=(n==='all'||c.dataset.n===n)?'':'none'}});
}}}});
</script>
</body></html>"""
    out = os.path.join(SITE_DIR, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"sito generato: {len(items)} offerte -> {os.path.relpath(out)}")

if __name__ == "__main__":
    build()
