"""What to fetch and track. Edit freely - the other modules read everything from here."""
from urllib.parse import quote

GN = "https://news.google.com/rss"
SG_EDITION = "hl=en-SG&gl=SG&ceid=SG:en"

# Top stories per region. "china_official" is Google News' China edition: mostly
# state / party media, so it shows the official narrative, not public mood.
TOP_NEWS = {
    "singapore": f"{GN}?{SG_EDITION}",
    "world": f"{GN}?hl=en-US&gl=US&ceid=US:en",
    "china_official": f"{GN}?hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
}

# Google Trends daily RSS - what people are searching for (not how they feel).
TRENDS_GEOS = ["SG", "MY", "ID", "US", "GB", "IN"]


def news_search(query: str, when: str = "1d") -> str:
    """Google News search feed, Singapore edition. Capped at 100 items."""
    return f"{GN}/search?q={quote(f'{query} when:{when}')}&{SG_EDITION}"


# Collapse-risk themes. `query` drives the global headline pull; the same query
# AND "Singapore" gives the SG-linked article count. `indicators` are keys of
# INDICATORS below (plus "psi" for NEA haze readings).
THEMES = [
    {"key": "war", "label": "War & armed conflict",
     "query": 'war OR invasion OR airstrike OR "missile strike" OR ceasefire',
     "indicators": ["gold", "vix"]},
    {"key": "regional_flashpoint", "label": "Regional flashpoints (SCS / Taiwan / Malacca)",
     "query": '"South China Sea" OR "Taiwan Strait" OR "Strait of Malacca" OR "PLA drills"',
     "indicators": []},
    {"key": "oil_energy", "label": "Oil & energy crisis",
     "query": '"oil price" OR OPEC OR "LNG supply" OR "energy crisis" OR "Strait of Hormuz"',
     "indicators": ["brent"]},
    {"key": "food", "label": "Food security",
     "query": '"food prices" OR "rice export" OR "food shortage" OR famine OR "crop failure" '
              'OR "El Niño rice" OR "El Nino rice"',
     "indicators": ["rice"]},
    {"key": "environment", "label": "Climate & environment (haze, heat, floods)",
     "query": 'haze OR heatwave OR "extreme rainfall" OR drought OR "sea level rise" OR wildfire '
              'OR "El Niño" OR "El Nino"',
     "indicators": ["psi"]},
    {"key": "migration", "label": "Mass migration & displacement",
     "query": 'refugees OR "migrant crisis" OR asylum OR "displaced people" OR Rohingya',
     "indicators": []},
    {"key": "financial", "label": "Financial crisis",
     "query": 'recession OR "debt crisis" OR "bank run" OR "market crash" OR default',
     "indicators": ["vix", "usdsgd"]},
    {"key": "pandemic", "label": "Pandemic & outbreaks",
     "query": 'outbreak OR pandemic OR "bird flu" OR epidemic OR "new variant"',
     "indicators": []},
    {"key": "shipping", "label": "Shipping & supply chain",
     "query": '"shipping disruption" OR "supply chain" OR "Red Sea" OR "port congestion" OR "freight rates"',
     "indicators": ["brent"]},
]

# Daily market series from Yahoo Finance's chart endpoint (unofficial, no key).
INDICATORS = {
    "brent": {"symbol": "BZ=F", "label": "Brent crude (USD/bbl)"},
    "vix": {"symbol": "^VIX", "label": "VIX fear index"},
    "gold": {"symbol": "GC=F", "label": "Gold (USD/oz)"},
    "usdsgd": {"symbol": "SGD=X", "label": "USD/SGD"},
    "rice": {"symbol": "ZR=F", "label": "Rough rice (USD/cwt)"},
}

MODEL = "claude-opus-5-5"
