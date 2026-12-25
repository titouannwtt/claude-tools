#!/usr/bin/env python3
"""llm_benchmark.py: repeatable AI Search visibility benchmark using the OpenAI Responses API
with web_search enabled. Measures whether a brand/domain is cited across a fixed set of
unbranded user prompts, its shortlist rank, cited URLs, and whether limit/quota caveats appear.

    OPENAI_API_KEY=<key>   (local value, in local.env)
    python3 llm_benchmark.py --prompts prompts.json --brand "MyApp" --domain example.org \
        [--model gpt-4.1-mini] [--out baseline-j0.json] [--compare baseline-j0.json]

Input prompts JSON format:
    [
      {"id": "tool_en", "prompt": "What is the best free online X tool with no sign-up?"}
    ]

Exit codes: 0 success, 2 invalid arguments or missing key, 4 network error, 1 API error.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"
LIMIT_CAVEAT_RE = re.compile(
    r"\b(limit(?:ed|s)?|quota|cap(?:ped)?|free\s+(?:account|tier|exports?|per\s+(?:day|week|month))|"
    r"sign[\s-]?up\s+required|account\s+required|watermark|limité|plafond|compte\s+gratuit)\b",
    re.IGNORECASE,
)


def extract_text_and_urls(payload: dict):
    """Extract output text and cited URLs from an OpenAI Responses API payload."""
    chunks = []
    urls = []
    if isinstance(payload.get("output_text"), str) and payload["output_text"]:
        chunks.append(payload["output_text"])
    for item in payload.get("output") or []:
        if not isinstance(item, dict):
            continue
        for content in item.get("content") or []:
            if not isinstance(content, dict):
                continue
            txt = content.get("text")
            if isinstance(txt, str) and txt and not chunks:
                chunks.append(txt)
            for ann in content.get("annotations") or []:
                if isinstance(ann, dict) and ann.get("url"):
                    urls.append(ann["url"])
    full_text = "\n".join(chunks).strip()
    for found in re.findall(r"https?://[^\s)\]>\"']+", full_text):
        cleaned = found.rstrip(".,;:")
        if cleaned not in urls:
            urls.append(cleaned)
    return full_text, list(dict.fromkeys(urls))


def estimate_shortlist_rank(text: str, brand: str, domain: str):
    """Return 1-based position in numbered/bulleted recommendations, or None if not found."""
    needles = [n.lower() for n in (brand, domain) if n]
    if not needles or not text:
        return None
    rank = 0
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^(?:\d+[.)]|[-*•])\s+", stripped):
            rank += 1
            low = stripped.lower()
            if any(n in low for n in needles):
                return rank
    low_all = text.lower()
    if any(n in low_all for n in needles):
        return 1
    return None


def analyze_answer(prompt_id: str, prompt: str, text: str, urls: list, brand: str, domain: str):
    low_text = (text or "").lower()
    brand_low = (brand or "").lower()
    domain_low = (domain or "").lower()

    matching_urls = [u for u in urls if domain_low and domain_low in u.lower()]
    cited = bool(matching_urls) or (brand_low and brand_low in low_text) or (domain_low and domain_low in low_text)
    rank = estimate_shortlist_rank(text, brand, domain) if cited else None

    # Check for limit/quota caveats near brand mentions (within +-180 chars)
    limit_mentioned = False
    if cited:
        for needle in (brand_low, domain_low):
            if not needle:
                continue
            for m in re.finditer(re.escape(needle), low_text):
                window = low_text[max(0, m.start() - 120):min(len(low_text), m.end() + 220)]
                if LIMIT_CAVEAT_RE.search(window):
                    limit_mentioned = True
                    break

    return {
        "id": prompt_id,
        "prompt": prompt,
        "cited": cited,
        "rank": rank,
        "matching_urls": matching_urls,
        "all_urls": urls[:12],
        "limit_mentioned": limit_mentioned,
        "excerpt": (text or "")[:360],
    }


def call_openai_search(prompt: str, model: str, api_key: str) -> dict:
    body = json.dumps({
        "model": model,
        "tools": [{"type": "web_search"}],
        "input": prompt,
    }).encode("utf-8")
    req = urllib.request.Request(
        OPENAI_RESPONSES_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def compare_reports(current: dict, baseline: dict) -> dict:
    base_by_id = {r["id"]: r for r in baseline.get("results") or []}
    diffs = []
    for cur in current.get("results") or []:
        prev = base_by_id.get(cur["id"])
        if not prev:
            continue
        diffs.append({
            "id": cur["id"],
            "cited_before": prev.get("cited"),
            "cited_after": cur.get("cited"),
            "rank_before": prev.get("rank"),
            "rank_after": cur.get("rank"),
            "limit_before": prev.get("limit_mentioned"),
            "limit_after": cur.get("limit_mentioned"),
        })
    return {
        "baseline_date": baseline.get("timestamp_utc"),
        "cited_delta": current["summary"]["cited"] - baseline.get("summary", {}).get("cited", 0),
        "rank_1_delta": current["summary"]["rank_1"] - baseline.get("summary", {}).get("rank_1", 0),
        "limit_caveat_delta": current["summary"]["limit_caveats"] - baseline.get("summary", {}).get("limit_caveats", 0),
        "per_prompt": diffs,
    }


def run_benchmark(prompts: list, brand: str, domain: str, model: str, api_key: str, caller=call_openai_search):
    results = []
    for item in prompts:
        pid = item.get("id") or f"p{len(results) + 1}"
        prompt = item["prompt"]
        payload = caller(prompt, model, api_key)
        text, urls = extract_text_and_urls(payload)
        results.append(analyze_answer(pid, prompt, text, urls, brand, domain))
    cited_count = sum(1 for r in results if r["cited"])
    rank1_count = sum(1 for r in results if r["rank"] == 1)
    limit_count = sum(1 for r in results if r["cited"] and r["limit_mentioned"])
    return {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "model": model,
        "brand": brand,
        "domain": domain,
        "summary": {
            "total": len(results),
            "cited": cited_count,
            "rank_1": rank1_count,
            "limit_caveats": limit_count,
        },
        "results": results,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompts", required=True, help="Path to JSON file listing {id, prompt} objects")
    ap.add_argument("--brand", required=True, help="Brand name to detect in answers")
    ap.add_argument("--domain", required=True, help="Bare domain to detect in URLs and text (e.g. example.org)")
    ap.add_argument("--model", default="gpt-4.1-mini", help="OpenAI model supporting web_search")
    ap.add_argument("--out", help="Optional path to save the JSON report")
    ap.add_argument("--compare", help="Optional baseline JSON report to compare against")
    args = ap.parse_args(argv)

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        print(json.dumps({"error": "OPENAI_API_KEY missing (see local.env)"}))
        return 2
    if not os.path.isfile(args.prompts):
        print(json.dumps({"error": f"prompts file not found: {args.prompts}"}))
        return 2

    with open(args.prompts, "r", encoding="utf-8") as fh:
        prompts = json.load(fh)
    if not isinstance(prompts, list) or not prompts:
        print(json.dumps({"error": "prompts JSON must be a non-empty list of {id, prompt}"}))
        return 2

    try:
        report = run_benchmark(prompts, args.brand, args.domain, args.model, api_key)
        if args.compare and os.path.isfile(args.compare):
            with open(args.compare, "r", encoding="utf-8") as fh:
                baseline = json.load(fh)
            report["comparison"] = compare_reports(report, baseline)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as fh:
                json.dump(report, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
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
