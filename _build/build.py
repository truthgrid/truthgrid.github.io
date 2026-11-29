"""Build the TruthGrid static website into dist/.

    _build/.venv/bin/python _build/build.py            # fetch latest YouTube videos, build
    _build/.venv/bin/python _build/build.py --offline  # skip the YouTube fetch, use data/videos.json

Inputs : _build/config.py, _build/templates/, content/articles/*.md, static/, data/videos.json
Output : dist/  (deployed to GitHub Pages by .github/workflows/deploy.yml)
"""
import hashlib
import json
import math
import re
import shutil
import ssl
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config as C  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "_build"
DIST = ROOT / "dist"
CONTENT = ROOT / "content" / "articles"
STATIC = ROOT / "static"
DATA = ROOT / "data" / "videos.json"
FOUNDER_DATA = ROOT / "data" / "founder_videos.json"
MAX_VIDEOS = 60

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "m": "http://search.yahoo.com/mrss/",
}


# ---------------------------------------------------------------- helpers
def fmt_date(d: date | datetime) -> str:
    return f"{d.day} {d.strftime('%b %Y')}"


def parse_iso(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def write(rel: str, text: str) -> None:
    """rel like '/news/' -> dist/news/index.html ; '/sitemap.xml' -> dist/sitemap.xml"""
    p = DIST / rel.lstrip("/")
    if rel.endswith("/") or rel == "":
        p = p / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def file_hash(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()[:8]


# ---------------------------------------------------------------- videos
def fetch_feed(channel_id: str) -> list[dict]:
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "TruthGridSiteBuilder/1.0"})
    try:  # python.org builds on macOS ship without root certificates; certifi fixes that
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
        root = ET.fromstring(r.read())
    out = []
    for e in root.findall("a:entry", NS):
        link = e.find("a:link", NS).get("href")
        desc = e.find("m:group/m:description", NS)
        out.append({
            "id": e.find("yt:videoId", NS).text,
            "title": e.find("a:title", NS).text.strip(),
            "url": link,
            "published": e.find("a:published", NS).text,
            "short": "/shorts/" in link,
            "desc": (desc.text or "").strip() if desc is not None else "",
        })
    return out


def load_videos(offline: bool, channel_id: str, data: Path) -> list[dict]:
    cached = json.loads(data.read_text(encoding="utf-8")) if data.exists() else []
    fresh = []
    if not offline:
        try:
            fresh = fetch_feed(channel_id)
            print(f"  fetched {len(fresh)} videos from YouTube")
        except Exception as exc:  # network or parse failure must not break the build
            print(f"  WARNING: could not fetch YouTube feed ({exc}); using cache of {len(cached)} videos")
    merged = {v["id"]: v for v in cached}
    merged.update({v["id"]: v for v in fresh})  # fresh data wins (titles can be edited)
    vids = sorted(merged.values(), key=lambda v: v["published"], reverse=True)[:MAX_VIDEOS]
    data.parent.mkdir(exist_ok=True)
    data.write_text(json.dumps(vids, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for v in vids:
        v["thumb"] = f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"
        v["date_fmt"] = fmt_date(parse_iso(v["published"]))
    return vids


# ---------------------------------------------------------------- articles
def parse_front_matter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        raise ValueError("missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k, _, v = line.partition(":")
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k.strip()] = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        else:
            meta[k.strip()] = v.strip("\"'")
    return meta, m.group(2)


def load_articles() -> list[dict]:
    md = markdown.Markdown(extensions=["extra", "sane_lists", "smarty"])
    arts = []
    for p in sorted(CONTENT.glob("*.md")):
        if p.name.startswith("_"):
            continue
        meta, body = parse_front_matter(p.read_text(encoding="utf-8"))
        if meta.get("draft", "").lower() == "true":
            continue
        for req in ("title", "date", "category", "summary"):
            if not meta.get(req):
                raise SystemExit(f"{p.name}: missing '{req}' in front matter")
        cat = meta["category"]
        if cat not in C.CATEGORIES:
            raise SystemExit(f"{p.name}: unknown category '{cat}'. Use one of: {', '.join(C.CATEGORIES)}")
        md.reset()
        html = md.convert(body)
        if meta.get("video"):
            vid = escape(meta["video"])
            html = (f'<a class="vcard wide" href="https://www.youtube.com/watch?v={vid}" data-video="{vid}" data-short="0" '
                    f'data-title="{escape(meta["title"])}" target="_blank" rel="noopener" style="margin-bottom:1.6em">'
                    f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy"><span class="kind">VIDEO</span>'
                    f'<span class="play"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></a>') + html
        words = len(re.sub(r"<[^>]+>", " ", html).split())
        d = date.fromisoformat(meta["date"])
        slug = p.stem
        a = {
            "slug": slug, "title": meta["title"], "summary": meta["summary"], "category": cat,
            "category_name": C.CATEGORIES[cat], "author": meta.get("author", "TruthGrid Desk"),
            "date": d, "date_iso": d.isoformat(), "date_fmt": fmt_date(d), "url": f"/news/{slug}/",
            "html": html, "reading_time": max(1, math.ceil(words / 220)), "notice": meta.get("notice", ""),
            "tags": meta.get("tags", []),
        }
        a["jsonld"] = json.dumps({
            "@context": "https://schema.org", "@type": "NewsArticle", "headline": a["title"],
            "datePublished": a["date_iso"], "description": a["summary"],
            "author": {"@type": "Organization", "name": a["author"]},
            "publisher": {"@type": "Organization", "name": C.SITE["name"], "logo": {"@type": "ImageObject", "url": f"{C.SITE['url']}/static/img/logo-512.png"}},
            "image": f"{C.SITE['url']}/static/img/og-image.jpg",
            "mainEntityOfPage": f"{C.SITE['url']}{a['url']}",
        }, ensure_ascii=False).replace("</", "<\\/")
        arts.append(a)
    arts.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    return arts


# ---------------------------------------------------------------- build
def main() -> None:
    offline = "--offline" in sys.argv
    print("Building TruthGrid site")
    videos = load_videos(offline, C.SOCIAL["youtube_channel_id"], DATA)
    founder_videos = load_videos(offline, C.SITE["founder"]["youtube_channel_id"], FOUNDER_DATA)
    articles = load_articles()
    print(f"  {len(videos)} videos, {len(founder_videos)} founder videos, {len(articles)} articles")

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(STATIC, DIST / "static")
    (DIST / "static" / "fonts").mkdir(parents=True, exist_ok=True)
    for f in (BUILD / "fonts").glob("*.woff2"):
        shutil.copy(f, DIST / "static" / "fonts" / f.name)
    (DIST / ".nojekyll").write_text("")

    same_as = [u for u in [C.SOCIAL["youtube_url"], C.SOCIAL["x_url"], C.SOCIAL["instagram_url"], C.SOCIAL["facebook_url"],
                           C.SOCIAL["telegram_url"], C.SOCIAL["whatsapp_channel_url"]] if u]
    org_jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "NewsMediaOrganization", "name": C.SITE["name"],
        "legalName": C.SITE["legal_name"], "url": C.SITE["url"], "logo": f"{C.SITE['url']}/static/img/logo-512.png",
        "description": C.SITE["description"], "sameAs": same_as,
        "founder": {"@type": "Person", "name": C.SITE["founder"]["name"], "alternateName": C.SITE["founder"]["brand"],
                    "sameAs": [C.SITE["founder"]["x_url"], C.SITE["founder"]["youtube_url"], C.SITE["founder"]["instagram_url"]]},
    }, ensure_ascii=False)

    env = Environment(loader=FileSystemLoader(BUILD / "templates"), autoescape=select_autoescape(["html"]))
    env.globals.update(
        site=C.SITE, social=C.SOCIAL, contact=C.CONTACT, forms=C.FORMS, donate=C.DONATE, ads=C.ADS,
        analytics=C.ANALYTICS, nav=C.NAV, explore=C.EXPLORE, categories=C.CATEGORIES, year=date.today().year,
        v_css=file_hash(STATIC / "css" / "style.css"), v_js=file_hash(STATIC / "js" / "site.js"),
        videos=videos, founder_videos=founder_videos, today_fmt=fmt_date(date.today()),
    )

    def render(tpl: str, path: str, out: str | None = None, **ctx) -> None:
        html = env.get_template(tpl).render(path=path, **ctx)
        write(out or path, html)

    render("index.html", "/", page_title=None, articles=articles, org_jsonld=org_jsonld)
    render("videos.html", "/videos/", page_title="Videos", page_description="Watch the latest TruthGrid videos and shorts: unbiased news and debates.")

    used = [(s, C.CATEGORIES[s]) for s in C.CATEGORIES if any(a["category"] == s for a in articles)]
    render("news.html", "/news/", page_title="News", articles=articles, used_categories=used,
           page_description="Reports, explainers and analysis from the TruthGrid newsroom.")
    for a in articles:
        render("article.html", a["url"], a=a, page_title=a["title"], page_description=a["summary"], og_type="article")

    pat = re.compile(r"\b(" + "|".join(re.escape(k) for k in C.DEBATE_KEYWORDS) + r")\b", re.I)
    render("debates.html", "/debates/", page_title="Debates", page_description="Two sides, no spin. Debates on the issues that matter.",
           debate_videos=[v for v in videos if pat.search(v["title"])],
           debate_articles=[a for a in articles if a["category"] == "debates"])
    render("about.html", "/about/", page_title="About", page_description=C.SITE["description"])
    render("contact.html", "/contact/", page_title="Contact & tips", page_description="Send a news tip, suggest a debate topic, request a correction or contact TruthGrid.")
    render("support.html", "/support/", page_title="Support TruthGrid", page_description="Support independent, unbiased news.")
    render("privacy.html", "/privacy/", page_title="Privacy & terms")
    render("404.html", "/404.html", out="/404.html", page_title="Page not found", noindex=True)

    # search index
    idx = [{"k": "Article", "t": a["title"], "s": a["summary"], "u": a["url"]} for a in articles]
    idx += [{"k": "Short" if v["short"] else "Video", "t": v["title"], "s": v["desc"][:160], "u": v["url"]} for v in videos]
    idx += [{"k": "Faizaan", "t": v["title"], "s": v["desc"][:160], "u": v["url"]} for v in founder_videos]
    write("/search-index.json", json.dumps(idx, ensure_ascii=False))

    # sitemap, robots, feed
    base = C.SITE["url"]
    pages = [(p, None) for p in ["/", "/videos/", "/news/", "/debates/", "/about/", "/contact/", "/support/", "/privacy/"]]
    pages += [(a["url"], a["date_iso"]) for a in articles]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, lm in pages:
        sm.append(f"<url><loc>{base}{p}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    sm.append("</urlset>")
    write("/sitemap.xml", "\n".join(sm))
    write("/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n")

    items = []
    for a in articles[:30]:
        pub = format_datetime(datetime.combine(a["date"], datetime.min.time(), tzinfo=timezone.utc))
        items.append(f"<item><title>{escape(a['title'])}</title><link>{base}{a['url']}</link><guid>{base}{a['url']}</guid>"
                     f"<pubDate>{pub}</pubDate><description>{escape(a['summary'])}</description></item>")
    write("/feed.xml", '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
          f"<title>{escape(C.SITE['name'])}</title><link>{base}/</link><description>{escape(C.SITE['description'])}</description>"
          f"<language>{C.SITE['lang']}</language>{''.join(items)}</channel></rss>")

    # reminders about unconfigured features
    todo = []
    if not C.FORMS["contact_endpoint"] and not C.CONTACT["email"]:
        todo.append("contact form (set FORMS.contact_endpoint or CONTACT.email)")
    if not C.FORMS["newsletter_endpoint"]:
        todo.append("newsletter (set FORMS.newsletter_endpoint)")
    if not any(v for k, v in C.DONATE.items() if k != "upi_name"):
        todo.append("donate (fill DONATE)")
    if not C.ADS["adsense_client"]:
        todo.append("ads (set ADS.adsense_client after AdSense approval)")
    if todo:
        print("  Not configured yet: " + "; ".join(todo))
    print(f"Done -> {DIST}")


if __name__ == "__main__":
    main()
