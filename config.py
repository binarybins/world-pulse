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

# The Straits Times public RSS feeds (free, no login): headline + one-line summary. Added
# 2026-11-03 for local depth; Google News SG above stays unchanged for comparability.
STRAITS_TIMES = {
    "singapore": "https://www.straitstimes.com/news/singapore/rss.xml",
    "business": "https://www.straitstimes.com/news/business/rss.xml",
}

# Single-outlet public RSS feeds (headline + one-line summary), added 2026-11-27 to balance
# the Western wires that dominate Google News US. Key "outlet:section" is the status name.
# - SCMP China (Hong Kong-based, Alibaba-owned): a China-close view between state media and
#   Western wires.
# - Al Jazeera English (Qatar-funded): Gulf / Middle East view. Only the all-news feed
#   exists; the section feeds 404.
OUTLETS = {
    "scmp:china": {"label": "South China Morning Post - China section",
                   "url": "https://www.scmp.com/rss/4/feed"},
    "aljazeera:all": {"label": "Al Jazeera English - all news",
                      "url": "https://www.aljazeera.com/xml/rss/all.xml"},
}

# Google Trends daily RSS - what people are searching for (not how they feel).
TRENDS_GEOS = ["SG", "MY", "ID", "US", "GB", "IN"]


def news_search(query: str, when: str = "1d") -> str:
    """Google News search feed, Singapore edition. Capped at 100 items."""
    return f"{GN}/search?q={quote(f'{query} when:{when}')}&{SG_EDITION}"


def news_search_between(query: str, after: str, before: str) -> str:
    """Same feed between two dates. Google's after/before window is fuzzy by about a day, so
    callers search wider than they need and filter on each item's pubDate."""
    return f"{GN}/search?q={quote(f'{query} after:{after} before:{before}')}&{SG_EDITION}"


# Catch-up searches per missed day (no run that day). Live lists (China hot lists, Trends,
# top-news editions) can't be replayed, so these are dated searches only.
CATCHUP_QUERIES = {"singapore": "Singapore", "china": "China"}
CATCHUP_DAYS_MAX = 7


# Markets & investing: Google News searches (Singapore edition, last 24h). Separate from the
# "financial" collapse theme, which only looks for crisis words.
MARKET_NEWS = {
    "global": '"stock market" OR stocks OR "bond yields" OR selloff OR "sell-off" OR "rate hike" '
              'OR "Federal Reserve" OR "earnings"',
    "asia": '"Asian markets" OR "Asian stocks" OR "Hang Seng" OR Nikkei OR IHSG OR "Jakarta Composite" '
            'OR KOSPI',
    "singapore": 'SGX OR "Straits Times Index" OR "Singapore shares" OR "Singapore stocks" OR REIT '
                 'OR "Singapore Savings Bonds" OR MAS',
}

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
     # extra headlines for the analyst only; kept out of `query` so sg_count stays comparable
     # (long OR chains make Google's result counts unstable)
     "extra_query": '"El Nino" crops OR "El Nino" harvest',
     "indicators": ["rice"]},
    {"key": "environment", "label": "Climate & environment (haze, heat, floods)",
     "query": 'haze OR heatwave OR "extreme rainfall" OR drought OR "sea level rise" OR wildfire '
              'OR "El Niño" OR "El Nino"',
     "extra_query": 'AMOC OR "Atlantic Meridional Overturning" OR "Atlantic ocean current"',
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
    # group "markets": shown in the Markets & investing section, not Hard indicators
    "spx": {"symbol": "^GSPC", "label": "S&P 500", "group": "markets"},
    "nasdaq": {"symbol": "^IXIC", "label": "Nasdaq Composite", "group": "markets"},
    "sox": {"symbol": "^SOX", "label": "Philadelphia Semiconductor (AI chips)", "group": "markets"},
    "us10y": {"symbol": "^TNX", "label": "US 10-year yield (%)", "group": "markets"},
    "sti": {"symbol": "^STI", "label": "Straits Times Index", "group": "markets"},
    "hsi": {"symbol": "^HSI", "label": "Hang Seng", "group": "markets"},
    "jkse": {"symbol": "^JKSE", "label": "Jakarta Composite", "group": "markets"},
}

# My holdings (holdings.py): shown in the report with 1-month and 7-day charts, prices in SGD.
# Display only: never sent to the analyst, so they don't change mood or proximity scoring.
# `times_fx` converts a USD quote to SGD with that FX symbol at the same moment.
# `marker` = an SGD -> foreign-currency fixed deposit: `value` is the rate it was changed at,
# `since` the date, `rate_pa` the deposit's simple interest. holdings.py draws the changed-at
# rate (dotted) and the breakeven rate (dashed): the rate at which principal + interest so far,
# changed back, returns the SGD put in. `sgd_rate_pa` = what the SGD would have earned instead
# (0 = compare with keeping the SGD idle). `dp` = decimals shown.
HOLDINGS = {
    "gold_sgd": {"symbol": "GC=F", "times_fx": "SGD=X", "label": "Gold (SGD/oz)"},
    "dbs": {"symbol": "D05.SI", "label": "DBS (D05)"},
    "ocbc": {"symbol": "O39.SI", "label": "OCBC (O39)"},
    "uob": {"symbol": "U11.SI", "label": "UOB (U11)"},
    "usdsgd": {"symbol": "SGD=X", "label": "USD/SGD (SGD per USD)", "dp": 4,
               # changed in May 2026, day not recorded: mid-month assumed
               "marker": {"value": 1.2820, "since": "2026-05-15", "rate_pa": 0.04, "sgd_rate_pa": 0.0}},
    "gbpsgd": {"symbol": "GBPSGD=X", "label": "GBP/SGD (SGD per GBP)", "dp": 4,
               "marker": {"value": 1.7203, "since": "2026-09-21", "rate_pa": 0.0385, "sgd_rate_pa": 0.0}},
}

# US stock themes (stock_ideas.py), added 2027-01-01. `etf` measures the theme's trend and its
# +15% odds; `stocks` are large US-listed names in it. `query` looks for the investor angle, over
# 7 days; the events behind a theme come from the rest of the brief.
# Changing a theme's `etf` breaks its track record, so add a new key instead.
TAKE_PROFIT = 0.15
STOCK_BENCHMARK = "SPY"
STOCK_THEMES = [
    {"key": "cybersecurity", "label": "Cybersecurity", "etf": "CIBR",
     "stocks": ["FTNT", "PANW", "CRWD", "ZS", "CHKP", "OKTA"],
     "query": '"cybersecurity stocks" OR "Fortinet stock" OR "CrowdStrike stock" OR "Palo Alto Networks stock"'},
    {"key": "ai_chips", "label": "AI chips", "etf": "SMH",
     "stocks": ["NVDA", "AVGO", "AMD", "TSM", "MU"],
     "query": '"chip stocks" OR "semiconductor stocks" OR "Nvidia stock"'},
    {"key": "software", "label": "Software", "etf": "IGV",
     "stocks": ["MSFT", "ORCL", "CRM", "NOW"],
     "query": '"software stocks" OR "Microsoft stock" OR "Oracle stock"'},
    {"key": "power_grid", "label": "Power grid & AI electricity", "etf": "GRID",
     "stocks": ["GEV", "ETN", "VRT", "PWR", "CEG"],
     "query": '"GE Vernova stock" OR "Vertiv stock" OR "utility stocks" OR "data center power" stocks'},
    {"key": "uranium", "label": "Uranium & nuclear", "etf": "URA",
     "stocks": ["CCJ", "CEG", "VST"],
     "query": '"uranium stocks" OR "nuclear stocks" OR "Cameco stock"'},
    {"key": "oil_gas", "label": "Oil & gas", "etf": "XLE",
     "stocks": ["XOM", "CVX", "COP", "LNG"],
     "query": '"oil stocks" OR "energy stocks" OR "Exxon stock" OR "Cheniere"'},
    {"key": "tankers", "label": "Shipping & tankers", "etf": "BOAT",
     "stocks": ["FRO", "STNG", "INSW"],
     "query": '"tanker stocks" OR "shipping stocks" OR "tanker rates"'},
    {"key": "defence", "label": "Defence", "etf": "ITA",
     "stocks": ["LMT", "RTX", "NOC", "GD"],
     "query": '"defense stocks" OR "defence stocks" OR "Lockheed Martin stock"'},
    {"key": "gold_miners", "label": "Gold miners", "etf": "GDX",
     "stocks": ["NEM", "AEM"],
     "query": '"gold miners" stocks OR "gold mining stocks" OR "Newmont stock"'},
    {"key": "copper", "label": "Copper miners", "etf": "COPX",
     "stocks": ["FCX", "SCCO"],
     "query": '"copper stocks" OR "copper price" OR "Freeport-McMoRan"'},
    {"key": "agriculture", "label": "Agriculture & fertiliser", "etf": "MOO",
     "stocks": ["DE", "NTR", "ADM"],
     "query": '"fertilizer stocks" OR "agriculture stocks" OR "Deere stock" OR "Nutrien"'},
    {"key": "healthcare", "label": "Healthcare & vaccines", "etf": "XLV",
     "stocks": ["LLY", "MRNA", "PFE", "TMO"],
     "query": '"healthcare stocks" OR "vaccine stocks" OR "Moderna stock" OR "Eli Lilly stock"'},
    {"key": "banks", "label": "US banks & financials", "etf": "XLF",
     "stocks": ["JPM", "BAC", "GS", "V"],
     "query": '"bank stocks" OR "JPMorgan stock" OR "financial stocks"'},
]

MODEL = "claude-opus-5-5"
