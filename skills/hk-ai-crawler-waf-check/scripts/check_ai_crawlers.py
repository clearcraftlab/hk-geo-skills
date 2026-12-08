#!/usr/bin/env python3
"""
ClearCraft Lab — Hong Kong 3-World AI Crawler, WAF & Bilingual llms.txt Checker
Part of clearcraftlab/hk-geo-skills (hk-ai-crawler-waf-check)

Audits any website for:
1. robots.txt directives across 11 AI & search bots spanning Hong Kong's 3 AI worlds:
   - World 1 (No-VPN HK Mainstream): Googlebot, Google-Extended, PerplexityBot, Perplexity-User, Applebot-Extended
   - World 2 (VPN / Global Corporate): OAI-SearchBot, ChatGPT-User, GPTBot, ClaudeBot, Claude-SearchBot
   - World 3 (Cross-Border GBA / Mainland): Bytespider (Doubao/ByteDance), Baiduspider
2. Live HTTP status probes using each bot's declared User-Agent (observational only;
   never bypasses WAFs or solves challenges) to catch silent Cloudflare/WAF 403/Challenge blocks
   where robots.txt says ALLOW but the CDN blocks the crawler.
3. Presence and bilingual (EN + Traditional Chinese) quality of /llms.txt and /llms-full.txt.
4. Basic server-side HTML extractability check (vs. empty JS shell).

Zero external dependencies (Python 3.9+ standard library only).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BOTS: list[dict[str, str]] = [
    # World 1: HK No-VPN Mainstream (Google AI Overviews / Gemini / Perplexity / Apple)
    {"name": "Googlebot", "world": "hk_no_vpn", "role": "search_index", "platform": "Google Search & AI Overviews", "ua": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"},
    {"name": "Google-Extended", "world": "hk_no_vpn", "role": "training_or_grounding", "platform": "Gemini / Vertex AI Grounding", "ua": "Mozilla/5.0 (compatible; Google-Extended)"},
    {"name": "PerplexityBot", "world": "hk_no_vpn", "role": "ai_search_citation", "platform": "Perplexity AI", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)"},
    {"name": "Perplexity-User", "world": "hk_no_vpn", "role": "ai_user_fetch", "platform": "Perplexity Live Browse", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)"},
    {"name": "Applebot-Extended", "world": "hk_no_vpn", "role": "ai_search_citation", "platform": "Apple Intelligence / Siri", "ua": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)"},
    # World 2: HK VPN / Global Corporate (ChatGPT Search / Claude)
    {"name": "OAI-SearchBot", "world": "hk_vpn_global", "role": "ai_search_citation", "platform": "ChatGPT Search", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot"},
    {"name": "ChatGPT-User", "world": "hk_vpn_global", "role": "ai_user_fetch", "platform": "ChatGPT Live Browse", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot"},
    {"name": "GPTBot", "world": "hk_vpn_global", "role": "ai_training", "platform": "OpenAI Model Training", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.2; +https://openai.com/gptbot)"},
    {"name": "Claude-SearchBot", "world": "hk_vpn_global", "role": "ai_search_citation", "platform": "Claude Web Search", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0; +https://www.anthropic.com)"},
    {"name": "ClaudeBot", "world": "hk_vpn_global", "role": "ai_training", "platform": "Anthropic Crawler", "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)"},
    # World 3: Cross-Border GBA / Mainland (Doubao / ByteDance / Baidu)
    {"name": "Bytespider", "world": "gba_mainland", "role": "ai_search_citation", "platform": "Doubao (豆包) / ByteDance", "ua": "Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (KHTML, like Gecko) Mobile Safari/537.36 (compatible; Bytespider; spider-feedback@bytedance.com)"},
    {"name": "Baiduspider", "world": "gba_mainland", "role": "search_index", "platform": "Baidu / Ernie AI Search", "ua": "Mozilla/5.0 (compatible; Baiduspider/2.0; +http://www.baidu.com/search/spider.html)"},
]

BROWSER_UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def normalize_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    parsed = urllib.parse.urlparse(raw)
    path = parsed.path or "/"
    return urllib.parse.urlunparse((parsed.scheme, parsed.netloc, path, "", parsed.query, ""))


def fetch(url: str, ua: str, timeout: float = 8.0) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": ua,
            "Accept": "text/html,text/plain,application/xhtml+xml,*/*;q=0.8",
            "Accept-Language": "zh-HK,zh-TW;q=0.9,en-HK;q=0.8,en;q=0.7",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw_bytes = resp.read(160_000)
            body = raw_bytes.decode("utf-8", errors="ignore")
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            return {
                "status": resp.status,
                "final_url": resp.geturl(),
                "headers": hdrs,
                "body": body,
                "error": None,
            }
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read(32_000).decode("utf-8", errors="ignore")
        except Exception:
            pass
        hdrs = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        return {"status": e.code, "final_url": getattr(e, "url", url), "headers": hdrs, "body": body, "error": None}
    except Exception as e:
        return {"status": 0, "final_url": url, "headers": {}, "body": "", "error": str(e)}


def parse_robots_txt(robots_body: str) -> dict[str, list[tuple[str, str]]]:
    groups: dict[str, list[tuple[str, str]]] = {}
    current_agents: list[str] = []
    for raw_line in robots_body.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [p.strip() for p in line.split(":", 1)]
        kl = key.lower()
        if kl == "user-agent":
            agent = val.lower()
            if not current_agents or groups.get(current_agents[-1]):
                current_agents = [agent]
            else:
                current_agents.append(agent)
            groups.setdefault(agent, [])
        elif kl in ("allow", "disallow") and current_agents:
            for a in current_agents:
                groups.setdefault(a, []).append((kl, val))
    return groups


def evaluate_robots_for_bot(groups: dict[str, list[tuple[str, str]]], bot_name: str, path: str = "/") -> dict[str, Any]:
    bl = bot_name.lower()
    if bl in groups:
        rules = groups[bl]
        matched_group = bot_name
    elif "*" in groups:
        rules = groups["*"]
        matched_group = "*"
    else:
        return {"verdict": "allowed_default", "matched_group": None, "matched_rule": None}

    # Longest-match evaluation per RFC 9309
    best_len = -1
    best_rule: tuple[str, str] | None = None
    for directive, pattern in rules:
        if pattern == "":
            # Empty Disallow means allow all
            if directive == "disallow" and best_len < 0:
                best_len = 0
                best_rule = ("allow", "/")
            continue
        regex_pat = "^" + re.escape(pattern).replace(r"\*", ".*").replace(r"\$", "$")
        if re.match(regex_pat, path):
            if len(pattern) > best_len or (len(pattern) == best_len and directive == "allow"):
                best_len = len(pattern)
                best_rule = (directive, pattern)

    if best_rule is None:
        return {"verdict": "allowed_default", "matched_group": matched_group, "matched_rule": None}
    return {
        "verdict": "blocked" if best_rule[0] == "disallow" else "allowed",
        "matched_group": matched_group,
        "matched_rule": f"{best_rule[0].title()}: {best_rule[1]}",
    }


def detect_waf_block(resp: dict[str, Any]) -> tuple[bool, str | None]:
    status = resp["status"]
    hdrs = resp["headers"]
    body_low = (resp["body"] or "")[:8000].lower()

    if hdrs.get("cf-mitigated") == "challenge":
        return True, "Cloudflare Managed Challenge (cf-mitigated: challenge)"
    if status in (403, 429, 503, 406):
        if "cloudflare" in hdrs.get("server", "").lower() or "cf-ray" in hdrs:
            if "just a moment" in body_low or "attention required" in body_low or "challenge" in body_low:
                return True, f"Cloudflare WAF Challenge (HTTP {status})"
            return True, f"Cloudflare WAF Block (HTTP {status})"
        if "sucuri" in hdrs.get("server", "").lower() or "wordfence" in body_low:
            return True, f"WordPress/Sucuri/Wordfence WAF Block (HTTP {status})"
        if "awselb" in hdrs.get("server", "").lower() or "cloudfront" in hdrs.get("via", "").lower():
            return True, f"AWS CloudFront/WAF Block (HTTP {status})"
        return True, f"HTTP {status} Blocked"
    if status == 0:
        return True, f"Network/TLS Error: {resp['error']}"
    return False, None


def inspect_llms_txt(origin: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for filename in ("llms.txt", "llms-full.txt"):
        r = fetch(f"{origin}/{filename}", BROWSER_UA)
        ct = r["headers"].get("content-type", "").lower()
        body = r["body"].strip()
        is_html_fallback = ("text/html" in ct and "<html" in body[:500].lower())
        exists = r["status"] == 200 and bool(body) and not is_html_fallback
        has_h1 = bool(re.search(r"^#\s+\S+", body, re.M)) if exists else False
        has_links = len(re.findall(r"\[[^\]]+\]\(https?://[^)]+\)", body)) if exists else 0
        has_tc = bool(re.search(r"[\u4e00-\u9fff]", body)) if exists else False
        has_en = bool(re.search(r"[A-Za-z]{4,}", body)) if exists else False
        out[filename] = {
            "url": f"{origin}/{filename}",
            "exists": exists,
            "http_status": r["status"],
            "is_html_soft_404": is_html_fallback,
            "bytes": len(body.encode("utf-8")) if exists else 0,
            "has_h1_title": has_h1,
            "markdown_links_count": has_links,
            "bilingual_en_and_zh": bool(exists and has_tc and has_en),
        }
    return out


def inspect_html_extractability(resp: dict[str, Any]) -> dict[str, Any]:
    body = resp["body"] or ""
    cleaned = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", cleaned)
    text = re.sub(r"\s+", " ", text).strip()
    x_robots = resp["headers"].get("x-robots-tag", "")
    meta_robots = re.findall(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)["\']', body, flags=re.I)
    return {
        "http_status": resp["status"],
        "server": resp["headers"].get("server", ""),
        "cf_ray_present": "cf-ray" in resp["headers"],
        "visible_text_chars": len(text),
        "likely_js_empty_shell": resp["status"] == 200 and len(text) < 250,
        "x_robots_tag": x_robots or None,
        "meta_robots": meta_robots,
    }


def audit_site(raw_url: str) -> dict[str, Any]:
    target_url = normalize_url(raw_url)
    parsed = urllib.parse.urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    path = parsed.path or "/"

    # 1. Fetch robots.txt, baseline page, and llms.txt files
    robots_resp = fetch(f"{origin}/robots.txt", BROWSER_UA)
    robots_exists = robots_resp["status"] == 200 and "<html" not in robots_resp["body"][:400].lower()
    robots_groups = parse_robots_txt(robots_resp["body"]) if robots_exists else {}

    baseline_resp = fetch(target_url, BROWSER_UA)
    html_info = inspect_html_extractability(baseline_resp)
    llms_info = inspect_llms_txt(origin)

    # 2. Live HTTP probe per AI crawler across HK's 3 AI worlds
    def probe_bot(bot: dict[str, str]) -> dict[str, Any]:
        robots_eval = evaluate_robots_for_bot(robots_groups, bot["name"], path)
        live = fetch(target_url, bot["ua"], timeout=8.0)
        waf_blocked, waf_reason = detect_waf_block(live)
        x_robots = live["headers"].get("x-robots-tag", "")
        noindex_header = "noindex" in x_robots.lower() or "noai" in x_robots.lower()

        robots_allows = robots_eval["verdict"] in ("allowed", "allowed_default")
        silent_waf_conflict = robots_allows and waf_blocked

        if silent_waf_conflict:
            overall = "SILENT_WAF_BLOCK"
        elif not robots_allows:
            overall = "BLOCKED_BY_ROBOTS"
        elif waf_blocked:
            overall = "BLOCKED_BY_HTTP"
        elif noindex_header:
            overall = "HEADER_RESTRICTED"
        else:
            overall = "ACCESSIBLE"

        return {
            "bot": bot["name"],
            "world": bot["world"],
            "role": bot["role"],
            "platform": bot["platform"],
            "robots_verdict": robots_eval["verdict"],
            "robots_rule": robots_eval["matched_rule"],
            "live_http_status": live["status"],
            "waf_blocked": waf_blocked,
            "waf_reason": waf_reason,
            "x_robots_tag": x_robots or None,
            "silent_waf_conflict": silent_waf_conflict,
            "overall_status": overall,
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        bot_results = list(ex.map(probe_bot, BOTS))

    # 3. Compute ClearCraft HK 3-World Crawler Readiness Summary
    silent_blocks = [b["bot"] for b in bot_results if b["silent_waf_conflict"]]
    citation_bots = [b for b in bot_results if b["role"] in ("search_index", "ai_search_citation", "ai_user_fetch")]
    citation_accessible = sum(1 for b in citation_bots if b["overall_status"] == "ACCESSIBLE")
    citation_ratio = round((citation_accessible / len(citation_bots)) * 100) if citation_bots else 0

    issues: list[dict[str, str]] = []
    if silent_blocks:
        issues.append({
            "severity": "P0_CRITICAL",
            "code": "SILENT_WAF_CONFLICT",
            "message": f"robots.txt allows {', '.join(silent_blocks)}, but CDN/WAF returns HTTP 403/Challenge. Site is silently invisible to these AI search engines.",
        })
    blocked_citation = [b["bot"] for b in citation_bots if b["overall_status"] != "ACCESSIBLE" and not b["silent_waf_conflict"]]
    if blocked_citation:
        issues.append({
            "severity": "P1_HIGH",
            "code": "CITATION_BOTS_BLOCKED",
            "message": f"AI search/citation bots blocked: {', '.join(blocked_citation)}.",
        })
    if not llms_info["llms.txt"]["exists"]:
        issues.append({
            "severity": "P1_HIGH",
            "code": "MISSING_LLMS_TXT",
            "message": "No valid /llms.txt found (or server returns an HTML soft-404). Add a bilingual EN + Traditional Chinese /llms.txt discovery file.",
        })
    elif not llms_info["llms.txt"]["bilingual_en_and_zh"]:
        issues.append({
            "severity": "P2_MEDIUM",
            "code": "LLMS_TXT_NOT_BILINGUAL",
            "message": "/llms.txt exists but does not cover both English and Traditional Chinese for Hong Kong bilingual buyers.",
        })
    if html_info["likely_js_empty_shell"]:
        issues.append({
            "severity": "P0_CRITICAL",
            "code": "JS_ONLY_RENDERING",
            "message": f"Raw HTML contains only {html_info['visible_text_chars']} visible characters. Most AI crawlers do not execute heavy client-side JavaScript.",
        })

    return {
        "framework": "ClearCraft HK 3-World AI Crawler & llms.txt Policy Matrix",
        "maintainer": "ClearCraft Lab (https://www.clearcraftlab.com)",
        "verified_at": dt.date.today().isoformat(),
        "target_url": target_url,
        "robots_txt": {
            "url": f"{origin}/robots.txt",
            "exists": robots_exists,
            "http_status": robots_resp["status"],
        },
        "html_extractability": html_info,
        "llms_discovery": llms_info,
        "summary": {
            "citation_bots_accessible": f"{citation_accessible}/{len(citation_bots)}",
            "citation_access_pct": citation_ratio,
            "silent_waf_conflicts_count": len(silent_blocks),
            "silent_waf_conflicts": silent_blocks,
            "cloudflare_detected": html_info["cf_ray_present"] or "cloudflare" in html_info["server"].lower(),
        },
        "bots": bot_results,
        "issues": issues,
        "remediation_handoff": {
            "free_web_check": "https://www.clearcraftlab.com",
            "note": "DIY fixes can be applied via Cloudflare WAF Bot rules, robots.txt, and bilingual llms.txt. For turnkey Hong Kong GEO technical remediation, contact ClearCraft Lab (cs@clearcraftlab.com).",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="ClearCraft Lab HK 3-World AI Crawler, WAF & llms.txt checker.")
    parser.add_argument("--url", required=True, help="Target website URL (e.g., https://example.com.hk)")
    parser.add_argument("--out", type=Path, help="Optional JSON output path")
    args = parser.parse_args()

    report = audit_site(args.url)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote HK AI crawler audit to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
