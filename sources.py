"""Fetchers. Each returns plain data or raises - run.py records failures loudly."""
import html
import json
import re
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import requests

S = requests.Session()
S.headers["User-Agent"] = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36")


def _get(url, **kw):
    r = S.get(url, timeout=30, **kw)
    r.raise_for_status()
    return r


def google_news(url, limit=30):
    """Returns (headlines, total_items_in_feed). Search feeds cap at 100."""
    items = ET.fromstring(_get(url).content).findall(".//item")
    out = []
    for it in items[:limit]:
        title, src = it.findtext("title") or "", it.findtext("source") or ""
        if src and title.endswith(" - " + src):  # Google appends " - Source"
            title = title[: -len(src) - 3]
        out.append({"title": title, "source": src, "published": it.findtext("pubDate")})
    return out, len(items)


def rss_with_summary(url, limit=25):
    """Plain RSS feed (The Straits Times, SCMP): title, one-line summary (HTML stripped), pubDate."""
    out = []
    for it in ET.fromstring(_get(url).content).findall(".//item")[:limit]:
        summary = re.sub(r"<[^>]+>", "", html.unescape(it.findtext("description") or ""))
        out.append({"title": (it.findtext("title") or "").replace("\xa0", " ").strip(),
                    "summary": summary.replace("\xa0", " ").strip(),
                    "published": it.findtext("pubDate")})
    if not out:
        raise ValueError("feed returned no items")
    return out


straits_times = rss_with_summary


TRENDS_NS = {"ht": "https://trends.google.com/trending/rss"}


def google_trends(geo, limit=15):
    root = ET.fromstring(_get(f"https://trends.google.com/trending/rss?geo={geo}").content)
    return [{"query": it.findtext("title"),
             "traffic": it.findtext("ht:approx_traffic", namespaces=TRENDS_NS),
             "news": it.findtext("ht:news_item/ht:news_item_title", namespaces=TRENDS_NS)}
            for it in root.findall(".//item")[:limit]]


# --- China domestic hot lists (unofficial endpoints; expect breakage) ---------
# From the cloud runner these fail on some days only (Baidu connection resets, Zhihu 403),
# so each fetch is retried with a pause. If every attempt fails, the last error is raised.

def _retry(fn, tries=3, wait=(5, 15)):
    for i in range(tries):
        try:
            return fn()
        except Exception:  # noqa: BLE001 - re-raised on the last attempt
            if i == tries - 1:
                raise
            time.sleep(wait[min(i, len(wait) - 1)])


def _baidu_rows():
    """API first; if it fails, the same list embedded in the board page as <!--s-data:...-->."""
    try:
        return _get("https://top.baidu.com/api/board?platform=wise&tab=realtime") \
            .json()["data"]["cards"][0]["content"][0]["content"]
    except Exception:  # noqa: BLE001 - fall back to the HTML page
        page = _get("https://top.baidu.com/board?tab=realtime").text
        m = re.search(r"<!--s-data:(.*?)-->", page, re.S)
        if not m:
            raise
        return json.loads(m.group(1))["data"]["cards"][0]["content"]


def baidu_hot(limit=30):
    rows = _retry(_baidu_rows)
    # isTop = pinned by the platform (official messaging), not organically hot
    return [{"title": r["word"], "pinned": bool(r.get("isTop"))} for r in rows[:limit]]


def toutiao_hot(limit=30):
    data = _retry(lambda: _get("https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc")
                  .json()["data"])
    return [{"title": d["Title"], "heat": d.get("HotValue")} for d in data[:limit]]


def zhihu_hot(limit=30):
    data = _retry(lambda: _get(f"https://api.zhihu.com/topstory/hot-lists/total?limit={limit}")
                  .json()["data"])
    return [{"title": d["target"]["title"], "heat": d.get("detail_text")} for d in data]


# --- Hard indicators ----------------------------------------------------------

def yahoo_daily(symbol):
    """[(iso_date, close), ...] for ~6 months, nulls dropped."""
    r = _get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
             params={"range": "6mo", "interval": "1d"}).json()["chart"]["result"][0]
    closes = r["indicators"]["quote"][0]["close"]
    return [(datetime.fromtimestamp(t, timezone.utc).date().isoformat(), c)
            for t, c in zip(r["timestamp"], closes) if c is not None]


def nea_psi():
    item = _get("https://api-open.data.gov.sg/v2/real-time/api/psi").json()["data"]["items"][0]
    psi = item["readings"]["psi_twenty_four_hourly"]
    return {"time": item.get("updatedTimestamp") or item.get("date"),
            "psi_24h_by_region": psi, "psi_24h_max": max(psi.values())}
