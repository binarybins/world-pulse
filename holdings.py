"""My holdings: gold in SGD/oz plus DBS, OCBC and UOB shares. Display only, never sent to the analyst.

  fetch(key)          -> {"daily": [(ts, price)], "hourly": [(ts, price)]} for one holding (run.py grabs it)
  table(holdings)     -> Markdown rows: latest, 1d / 7d / 1M change, 1M range
  write_svg(h, path)  -> small multiples: 1 month (daily closes) and 7 days (hourly) per holding

Gold has no SGD quote on Yahoo, so it is COMEX gold futures (GC=F, USD/oz) times USD/SGD
(SGD=X) at the same moment: for each gold point, the latest FX point at or before it.
"""
import bisect
from datetime import datetime, timedelta, timezone
from html import escape

import sources
from config import HOLDINGS

SGT = timezone(timedelta(hours=8))


def _chart(symbol, rng, interval):
    r = sources._get(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
                     params={"range": rng, "interval": interval}).json()["chart"]["result"][0]
    pts = [(t, c) for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c is not None]
    if len(pts) < 2:
        raise ValueError(f"{symbol} {rng}/{interval}: only {len(pts)} points")
    return pts


def _times_fx(gold, fx):
    """Gold USD/oz -> SGD/oz using the latest FX point at or before each gold point."""
    fx_t = [t for t, _ in fx]
    return [(t, g * fx[max(0, bisect.bisect_right(fx_t, t) - 1)][1]) for t, g in gold]


def fetch(key):
    h = HOLDINGS[key]
    out = {}
    for name, rng, iv in [("daily", "1mo", "1d"), ("hourly", "7d", "1h")]:
        pts = _chart(h["symbol"], rng, iv)
        if h.get("times_fx"):
            pts = _times_fx(pts, _chart(h["times_fx"], rng, iv))
        out[name] = pts
    return out


def _pct(a, b):
    return (a / b - 1) * 100


def _when(ts):
    return datetime.fromtimestamp(ts, SGT).strftime("%d %b %H:%M")


def table(holdings):
    rows = ["| Holding | Latest (SGD) | As of (SGT) | 1d | 7d | 1M | 1M low-high | vs marker |",
            "|---|---|---|---|---|---|---|---|"]
    for key, h in holdings.items():
        cfg = HOLDINGS.get(key, {"label": key})
        if not h:
            rows.append(f"| {cfg['label']} | n/a | fetch failed | | | | | |")
            continue
        dp, mk = cfg.get("dp", 2), cfg.get("marker")
        d, hr = [p for _, p in h["daily"]], h["hourly"]
        last_t, last = hr[-1]
        vs = f"{_pct(last, mk['value']):+.1f}% vs {mk['value']:.{dp}f}" if mk else ""
        rows.append(f"| {cfg['label']} | {last:,.{dp}f} | {_when(last_t)} | {_pct(d[-1], d[-2]):+.1f}% "
                    f"| {_pct(last, hr[0][1]):+.1f}% | {_pct(last, d[0]):+.1f}% "
                    f"| {min(d):,.{dp}f} - {max(d):,.{dp}f} | {vs} |")
    return rows


# --- SVG small multiples (static: it is shown as an image in the Markdown report) ------------

PW, PH, GAP, TOP = 440, 150, 24, 36   # panel size, gap between panels, title band per row
M = {"l": 58, "r": 10, "t": 30, "b": 22}  # plot margins inside a panel

STYLE = """
.bg{fill:#fcfcfb}.ink{fill:#0b0b0b}.ink2{fill:#52514e}.tick{fill:#898781;font-size:11px}
.grid{stroke:#e1e0d9;stroke-width:1}.line{stroke:#2a78d6;stroke-width:2;fill:none;stroke-linejoin:round}
.area{fill:#2a78d6;fill-opacity:.08}.dot{fill:#2a78d6;stroke:#fcfcfb;stroke-width:2}
.mark{stroke:#52514e;stroke-width:1.5;stroke-dasharray:5 4}
.halo{stroke:#fcfcfb;stroke-width:4;stroke-linejoin:round;paint-order:stroke}
@media (prefers-color-scheme: dark){.bg{fill:#1a1a19}.ink{fill:#f0efec}.ink2{fill:#c3c2b7}
.grid{stroke:#2c2c2a}.mark{stroke:#c3c2b7}.halo{stroke:#1a1a19}.line{stroke:#3987e5}.area{fill:#3987e5}.dot{fill:#3987e5;stroke:#1a1a19}}
text{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;font-variant-numeric:tabular-nums}
"""


def _nice_ticks(lo, hi, n=3):
    if hi == lo:
        return [lo]
    step = (hi - lo) / (n - 1)
    return [lo + i * step for i in range(n)]


def _panel(x0, y0, title, pts, daily, dp=2, marker=None):
    """One line panel. x = point index, so overnight / weekend gaps are closed up.
    marker: {"value", "label"} -> dashed reference line, always inside the y range."""
    vals = [p for _, p in pts]
    lo, hi = min(vals), max(vals)
    if marker:
        lo, hi = min(lo, marker["value"]), max(hi, marker["value"])
    pad = (hi - lo) * 0.08 or abs(hi) * 0.01 or 1
    lo, hi = lo - pad, hi + pad
    iw, ih, n = PW - M["l"] - M["r"], PH - M["t"] - M["b"], len(pts)
    x = lambda i: x0 + M["l"] + i * iw / (n - 1)  # noqa: E731
    y = lambda v: y0 + M["t"] + (hi - v) / (hi - lo) * ih  # noqa: E731
    chg = _pct(vals[-1], vals[0])
    s = [f'<text x="{x0 + M["l"]}" y="{y0 + 14}" class="ink" font-size="13" font-weight="600">{escape(title)}</text>',
         f'<text x="{x0 + PW - M["r"]}" y="{y0 + 14}" class="ink2" font-size="12" text-anchor="end">'
         f'{vals[-1]:,.{dp}f} ({chg:+.1f}%)</text>']
    for t in _nice_ticks(min(vals), max(vals)):
        s.append(f'<line x1="{x0 + M["l"]}" x2="{x0 + PW - M["r"]}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="grid"/>')
        s.append(f'<text x="{x0 + M["l"] - 6}" y="{y(t) + 4:.1f}" class="tick" text-anchor="end">{t:,.{dp}f}</text>')
    if marker:
        my = y(marker["value"])
        s.append(f'<line x1="{x0 + M["l"]}" x2="{x0 + PW - M["r"]}" y1="{my:.1f}" y2="{my:.1f}" class="mark"/>')
        # label above the line unless that runs into the title band
        ly = my - 5 if my - 5 > y0 + M["t"] + 8 else my + 13
        s.append(f'<text x="{x0 + M["l"] + 4}" y="{ly:.1f}" class="ink2 halo" font-size="11">'
                 f'{escape(marker["label"])} {marker["value"]:.{dp}f}</text>')
    # x labels: daily -> ~5 evenly spaced dates; hourly -> first point of each SGT day
    days = [datetime.fromtimestamp(t, SGT) for t, _ in pts]
    if daily:
        idx = sorted({round(i * (n - 1) / 4) for i in range(5)})
    else:
        idx = [i for i in range(n) if i == 0 or days[i].date() != days[i - 1].date()]
        idx = [i for k, i in enumerate(idx) if k == 0 or x(i) - x(idx[k - 1]) > 50]
    for i in idx:
        s.append(f'<text x="{x(i):.1f}" y="{y0 + PH - 6}" class="tick" text-anchor="middle">'
                 f'{days[i]:%d %b}</text>')
    line = " ".join(f"{'M' if i == 0 else 'L'}{x(i):.1f} {y(v):.1f}" for i, v in enumerate(vals))
    s.append(f'<path d="{line} L{x(n - 1):.1f} {y0 + M["t"] + ih} L{x(0):.1f} {y0 + M["t"] + ih} Z" class="area"/>')
    s.append(f'<path d="{line}" class="line"/>')
    s.append(f'<circle cx="{x(n - 1):.1f}" cy="{y(vals[-1]):.1f}" r="4" class="dot"/>')
    return s


def write_svg(holdings, path, day):
    keys = [k for k, h in holdings.items() if h]
    W, H = 2 * PW + GAP, TOP + len(keys) * (PH + GAP)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'role="img" aria-label="Holdings: 1-month and 7-day price lines, {day}">',
         f"<style>{STYLE}</style>", f'<rect width="{W}" height="{H}" rx="10" class="bg"/>',
         f'<text x="12" y="22" class="ink2" font-size="12">Left: past month, daily closes · '
         f'Right: past 7 days, hourly · prices in SGD · {day}</text>']
    for r, key in enumerate(keys):
        cfg = HOLDINGS[key]
        y0, label, kw = TOP + r * (PH + GAP), cfg["label"], {"dp": cfg.get("dp", 2), "marker": cfg.get("marker")}
        s += _panel(0, y0, f"{label} · 1 month", holdings[key]["daily"], daily=True, **kw)
        s += _panel(PW + GAP, y0, f"{label} · 7 days", holdings[key]["hourly"], daily=False, **kw)
    s.append("</svg>")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(s), encoding="utf-8")
    return path
