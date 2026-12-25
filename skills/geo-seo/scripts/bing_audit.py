#!/usr/bin/env python3
"""bing_audit.py: read-only audit of a site in Bing Webmaster Tools (the upstream search index
used by Bing, Copilot and partly ChatGPT Search).

    BING_WEBMASTER_API_KEY=<key>   (local value, in local.env)
    python3 bing_audit.py --site https://example.org/ [--days 21] [--top 15]

Outputs JSON on stdout: daily traffic (clicks, impressions), daily crawl stats (InIndex,
CrawledPages, InLinks, HTTP 2xx/4xx/5xx), top pages and top queries.
Exit codes: 0 success, 2 invalid arguments or missing key, 4 network error, 1 API error.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API_BASE = "https://ssl.bing.com/webmaster/api.svc/json"


def parse_bing_date(raw: str) -> str:
    """Convert Bing Webmaster '/Date(1797552000000)/' timestamps to YYYY-MM-DD (UTC)."""
    m = re.search(r"(-?\d+)", raw or "")
    if not m:
        return raw or ""
    ms = int(m.group(1))
    return datetime.fromtimestamp(ms / 1000.0, tz=timezone.utc).strftime("%Y-%m-%d")


def fetch_json(method: str, api_key: str, params=None):
    query = {"apikey": api_key}
    if params:
        query.update(params)
    url = f"{API_BASE}/{method}?{urllib.parse.urlencode(query)}"
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "geo-seo-bing-audit/1.0"},
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def summarize_daily(items, days: int, fields):
    rows = []
    for item in items or []:
        day = parse_bing_date(item.get("Date", ""))
        row = {"date": day}
        for f in fields:
            if f in item:
                row[f] = item[f]
        rows.append(row)
    rows.sort(key=lambda x: x["date"])
    return rows[-days:] if days > 0 else rows


def summarize_top(items, top: int):
    agg = {}
    for item in items or []:
        key = item.get("Query") or ""
        if not key:
            continue
        entry = agg.setdefault(key, {"item": key, "clicks": 0, "impressions": 0, "positions": []})
        entry["clicks"] += int(item.get("Clicks") or 0)
        entry["impressions"] += int(item.get("Impressions") or 0)
        pos = item.get("AvgImpressionPosition")
        if isinstance(pos, (int, float)) and pos > 0:
            entry["positions"].append(pos)
    out = []
    for entry in agg.values():
        pos_list = entry.pop("positions")
        entry["avg_position"] = round(sum(pos_list) / len(pos_list), 1) if pos_list else None
        out.append(entry)
    out.sort(key=lambda x: (-x["impressions"], -x["clicks"], x["item"]))
    return out[:top]


def run_audit(site: str, api_key: str, days: int = 21, top: int = 15, fetcher=fetch_json):
    rank_items = fetcher("GetRankAndTrafficStats", api_key, {"siteUrl": site}).get("d", [])
    crawl_items = fetcher("GetCrawlStats", api_key, {"siteUrl": site}).get("d", [])
    page_items = fetcher("GetPageStats", api_key, {"siteUrl": site}).get("d", [])
    query_items = fetcher("GetQueryStats", api_key, {"siteUrl": site}).get("d", [])

    traffic = summarize_daily(rank_items, days, ("Clicks", "Impressions"))
    crawl = summarize_daily(
        crawl_items,
        days,
        ("InIndex", "CrawledPages", "InLinks", "Code2xx", "Code301", "Code4xx", "Code5xx", "CrawlErrors"),
    )
    latest_crawl = crawl[-1] if crawl else {}
    return {
        "site": site,
        "days_requested": days,
        "latest_crawl": latest_crawl,
        "traffic_daily": traffic,
        "crawl_daily": crawl,
        "top_pages": summarize_top(page_items, top),
        "top_queries": summarize_top(query_items, top),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", required=True, help="Verified site URL in Bing Webmaster Tools (e.g. https://example.org/)")
    ap.add_argument("--days", type=int, default=21, help="Number of recent days to return (default: 21)")
    ap.add_argument("--top", type=int, default=15, help="Number of top pages and queries (default: 15)")
    args = ap.parse_args(argv)

    api_key = os.environ.get("BING_WEBMASTER_API_KEY", "").strip()
    if not api_key:
        print(json.dumps({"error": "BING_WEBMASTER_API_KEY missing (see local.env)"}))
        return 2
    if not re.match(r"^https?://", args.site):
        print(json.dumps({"error": "site must start with http:// or https://"}))
        return 2

    try:
        report = run_audit(args.site, api_key, days=args.days, top=args.top)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except urllib.error.HTTPError as e:
        print(json.dumps({"error": f"HTTP {e.code}: {e.reason}"}))
        return 1
    except urllib.error.URLError as e:
        print(json.dumps({"error": f"network: {e}"}))
        return 4


if __name__ == "__main__":
    sys.exit(main())
