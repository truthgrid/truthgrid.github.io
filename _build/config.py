"""All site settings in one place. Edit this file, then rebuild with `python _build/build.py`.

Anything left empty ("") is treated as "not configured yet": the related feature either
hides itself or shows a friendly fallback. Search this file for TODO to see what is missing.
"""

SITE = {
    "name": "TruthGrid",
    "legal_name": "TruthGrid Media",
    "tagline": "Unbiased news. Real debates. A voice for the common man.",
    "description": (
        "TruthGrid is an independent media outlet built for speed, impact and truth. "
        "Short-form news, debates and a voice for the common man. #NoBiasNews"
    ),
    "url": "https://truthgrid.github.io",  # no trailing slash; change if a custom domain is added
    "lang": "en",
    "locale": "en_IN",
    "hashtags": ["#NoBiasNews", "#BreakingBias"],
    "founder": {
        "name": "Syed Faizaan",
        "title": "Founder",
        "brand": "Faizaan Unscripted",  # his personal channel / show
        "bio": (
            "Host of Faizaan Unscripted and founder of TruthGrid. He takes the most complicated issues in "
            "politics, history and geopolitics and breaks them down into short, simple videos."
        ),
        "tagline": "You either know the truth, or you get played.",
        "x_handle": "FaizUnscripted",
        "x_url": "https://x.com/FaizUnscripted",
        "youtube_url": "https://www.youtube.com/@FaizaanUnscripted",
        "youtube_channel_id": "UCJVQ99Nd9DkZxOvZgf6BKEA",
        "instagram_url": "https://www.instagram.com/faizaanUnscripted",
    },
}

SOCIAL = {
    "youtube_channel_id": "UCcyWigP26YirT9cU1a_2rlA",
    "youtube_url": "https://www.youtube.com/@Truth_Grid",
    "x_handle": "TruthGrid",
    "x_url": "https://x.com/TruthGrid",
    "instagram_url": "https://www.instagram.com/truth_grid",
    "facebook_url": "https://www.facebook.com/share/1CthpfkXiL/",
    # Not used (leave "" to hide)
    "telegram_url": "",
    "whatsapp_channel_url": "",
}

# Public contact details. "email" receives the contact-form fallback (mailto) and is shown first.
CONTACT = {
    "email": "Truthgrid1@gmail.com",
    "founder_email": "faizaanunscripted@gmail.com",
}

# Forms. The site is static, so forms post to a third-party service.
# TODO: pick one and paste its endpoint here.
#   contact_endpoint:    Formspree ("https://formspree.io/f/xxxx") or Web3Forms ("https://api.web3forms.com/submit")
#   web3forms_key:       only for Web3Forms
#   newsletter_endpoint: Buttondown ("https://buttondown.com/api/emails/embed-subscribe/<username>") or similar
FORMS = {
    "contact_endpoint": "",
    "web3forms_key": "",
    "newsletter_endpoint": "",
}

# Support / donate. TODO: fill in whichever you use (leave "" to hide).
DONATE = {
    "upi_id": "8861660968@ybl",  # shows a "Pay by UPI" button for phones
    "upi_name": "TruthGrid",
    "buymeacoffee_url": "https://buymeacoffee.com/truthgrid",  # from @FaizUnscripted's X bio
    "paypal_url": "",
    "other_url": "",  # Razorpay / Patreon / Ko-fi page etc.
    "youtube_join_url": "",  # channel membership link, if enabled
}

# Ads. TODO: after Google AdSense approves the site, add the publisher id (ca-pub-XXXXXXXXXXXXXXXX)
# and the ad-unit slot ids. Until then no ad code is loaded and no empty boxes are shown.
ADS = {
    "adsense_client": "",
    "slot_home": "",
    "slot_article": "",
    "slot_sidebar": "",
}

# Optional privacy-friendly analytics (e.g. Plausible domain, "truthgrid.github.io"). Empty = off.
ANALYTICS = {
    "plausible_domain": "",
}

# "Explore different topics" cards: the founder's channels.
EXPLORE = [
    {
        "name": "Faizaan Unscripted",
        "topic": "Politics, history & geopolitics",
        "text": "Complicated issues broken down into short, simple videos.",
        "url": "https://www.youtube.com/@FaizaanUnscripted",
    },
    {
        "name": "Faizaan Trade Talks",
        "topic": "Global trade, supply chains & AI",
        "text": "The world of trade, supply chains and AI explained in short, easy videos. Free knowledge, no courses.",
        "url": "https://www.youtube.com/@FaizaanTradeTalks",
    },
]

NAV = [
    ("Home", "/"),
    ("Videos", "/videos/"),
    ("News", "/news/"),
    ("Debates", "/debates/"),
    ("About", "/about/"),
    ("Contact", "/contact/"),
]

# Article categories. The slug is used in URLs and in each article's front matter.
CATEGORIES = {
    "world": "World",
    "india": "India",
    "politics": "Politics",
    "explainers": "Explainers",
    "debates": "Debates",
    "updates": "TruthGrid Updates",
}

# Videos whose title contains one of these words appear on the Debates page.
DEBATE_KEYWORDS = ["debate", "vs", "face-off", "faceoff", "panel"]
