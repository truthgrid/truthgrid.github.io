# TruthGrid website

Website for **TruthGrid** (TruthGrid Media): unbiased news, debates and a voice for the common man.

- YouTube: https://www.youtube.com/@Truth_Grid
- X: https://x.com/TruthGrid
- Live site (after deploy): https://truthgrid.github.io

Static site built with Python and deployed to GitHub Pages, the same way as Zeen Arts.

## What it does

| Feature | How |
|---|---|
| Latest videos and shorts | Pulled from the channel's YouTube RSS feed at build time. A GitHub Action rebuilds every 3 hours. Click a card to play in a pop-up. |
| News articles | Markdown files in `content/articles/`. |
| Debates page | Shows videos whose title has "debate", "vs", "panel" etc. (see `DEBATE_KEYWORDS`), plus articles in the `debates` category. |
| Search | Client-side, over articles and videos (`/search-index.json`). Press `/` on any page. |
| Dark / light toggle | Saved in the visitor's browser. Dark is the default. |
| Newsletter, contact form, donate, ads | Switched on from `_build/config.py` (see below). |

## Everyday tasks

**Preview locally**
```bash
python3 -m venv _build/.venv && _build/.venv/bin/pip install -r requirements.txt   # once
_build/.venv/bin/python _build/build.py
cd dist && python3 -m http.server 8000      # open http://localhost:8000
```

**Add an article**: copy `content/articles/_template.md.txt` to `content/articles/my-story.md`, edit, commit and push. The site rebuilds itself.

**Change logo or colours**: replace `_src/logo-youtube.jpg`, run `_build/.venv/bin/python _build/make_assets.py`. Colours are the variables at the top of `static/css/style.css`.

## Switch on the remaining features (`_build/config.py`, search for TODO)

- **Contact form**: create a free form at [Formspree](https://formspree.io) (or [Web3Forms](https://web3forms.com)) and paste its endpoint into `FORMS.contact_endpoint`. Or just set `CONTACT.email`.
- **Newsletter**: create a free [Buttondown](https://buttondown.com) account and paste its embed-subscribe URL into `FORMS.newsletter_endpoint`.
- **Donate**: fill `DONATE` (UPI ID, Buy Me a Coffee, PayPal, YouTube membership).
- **Ads**: apply for Google AdSense with the live site URL. After approval, set `ADS.adsense_client` and the slot IDs. Add a cookie-consent banner if you serve visitors in the EU/UK.
- **Social links**: add Instagram, Facebook, Telegram or WhatsApp URLs to `SOCIAL`.

## Layout

```
_build/config.py       all site settings
_build/build.py        builds dist/
_build/templates/      page templates
_build/make_assets.py  logo variants, favicons, share image
content/articles/      articles (Markdown)
data/videos.json       cached video list (kept up to date by the GitHub Action)
static/                css, js, images (fonts are in _build/fonts)
.github/workflows/     build and deploy to GitHub Pages
```

Fonts: Playfair Display and Inter (SIL Open Font License).
