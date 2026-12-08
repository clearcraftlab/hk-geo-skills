#!/usr/bin/env python3
"""
ClearCraft Lab — Unified Brand & Domain Availability Verifier (hk-geo-brand-namer)

Checks global and Hong Kong domains (authoritative WHOIS/RDAP + HKIRC DNS heuristic),
Apple App Store (HK/US), Google Play (HK/US best-effort), GitHub handles & repos,
close .com variants, and produces official HK & international trademark/registry links.

Zero external Python dependencies required (Python 3.9+ stdlib only).

Attribution:
  Multi-surface verification flow (RDAP + DoH fallback, iTunes Search API, GitHub checks,
  and Nice classes 9/35/42 trademark deep links) adapted from Namevet
  (https://github.com/MikaStiebitz/Availability-Checker, MIT License,
  Copyright (c) 2026 Mika Stiebitz), extended and refactored for Hong Kong (.hk/.com.hk,
  Verisign domain-prefix WHOIS, sequential .ai WHOIS, HK ICRIS/IPD/CNIPA links, and
  evidence-tier tagging) by ClearCraft Lab (https://www.clearcraftlab.com).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

UA = "ClearCraftLab-HK-GEO-Brand-Namer/1.0 (+https://github.com/clearcraftlab/hk-geo-skills)"
DEFAULT_TLDS = ["com", "hk", "com.hk", "ai", "io", "co", "app", "dev", "net", "org", "de", "eu"]
DEFAULT_COUNTRIES = ["hk", "us"]
MAX_BATCH = 25

WHOIS_SERVERS: dict[str, tuple[str, str, tuple[str, ...]]] = {
    # tld: (server, query_template, free_markers_lowercase)
    "com": ("whois.verisign-grs.com", "domain {domain}", ("no match for domain",)),
    "net": ("whois.verisign-grs.com", "domain {domain}", ("no match for domain",)),
    "org": ("whois.pir.org", "{domain}", ("domain not found", "not found")),
    "io": ("whois.nic.io", "{domain}", ("domain not found", "not found")),
    "co": ("whois.registry.co", "{domain}", ("not found", "no data found")),
    "ai": ("whois.nic.ai", "{domain}", ("domain not found", "no match", "not found")),
    "cn": ("whois.cnnic.cn", "{domain}", ("no matching record", "not found")),
}

RDAP_OVERRIDES: dict[str, str] = {
    "de": "https://rdap.denic.de/domain/",
}

HK_DNS_SERVER = "c.hkirc.net.hk"


def to_label(name: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", name.lower().strip()).strip("-")


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def http_get(url: str, headers: dict[str, str] | None = None, timeout: float = 7.0, method: str = "GET") -> tuple[int, str, str, dict[str, str]]:
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = "" if method == "HEAD" else resp.read().decode("utf-8", errors="ignore")
            return resp.status, resp.geturl(), body, dict(resp.headers.items())
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = "" if method == "HEAD" else e.read().decode("utf-8", errors="ignore")
        except Exception:
            pass
        return e.code, getattr(e, "url", url), body, dict(e.headers.items()) if e.headers else {}
    except Exception as e:
        return 0, url, str(e), {}


def whois_query(server: str, query: str, timeout: float = 6.0) -> str | None:
    try:
        with socket.create_connection((server, 43), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall((query + "\r\n").encode("utf-8"))
            chunks: list[bytes] = []
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                chunks.append(data)
        return b"".join(chunks).decode("utf-8", errors="ignore")
    except Exception:
        return None


def check_whois_tld(domain: str, tld: str, retries: int = 2, delay: float = 0.35) -> dict[str, Any]:
    server, template, free_markers = WHOIS_SERVERS[tld]
    q = template.format(domain=domain)
    for attempt in range(retries + 1):
        txt = whois_query(server, q)
        if txt and txt.strip():
            low = txt.lower()
            if any(m in low for m in free_markers):
                return {
                    "domain": domain,
                    "tld": tld,
                    "status": "available",
                    "method": f"whois-{server}",
                    "confidence": "authoritative",
                }
            # Guard against transient rate-limit notices
            if any(rl in low for rl in ("rate limit", "too many requests", "quota exceeded", "try again")):
                time.sleep(delay * (attempt + 2))
                continue
            return {
                "domain": domain,
                "tld": tld,
                "status": "taken",
                "method": f"whois-{server}",
                "confidence": "authoritative",
            }
        time.sleep(delay * (attempt + 1))
    return check_doh_dns(domain, tld)


def check_hkirc_dns(domain: str, tld: str) -> dict[str, Any]:
    if shutil.which("dig"):
        try:
            out = subprocess.check_output(
                ["dig", f"@{HK_DNS_SERVER}", domain, "NS", "+noall", "+comments", "+answer"],
                timeout=5,
                stderr=subprocess.DEVNULL,
            ).decode("utf-8", errors="ignore")
            if "status: NXDOMAIN" in out:
                return {
                    "domain": domain,
                    "tld": tld,
                    "status": "available",
                    "method": f"dns-hkirc-ns ({HK_DNS_SERVER})",
                    "confidence": "heuristic",
                }
            if "status: NOERROR" in out:
                return {
                    "domain": domain,
                    "tld": tld,
                    "status": "taken",
                    "method": f"dns-hkirc-ns ({HK_DNS_SERVER})",
                    "confidence": "heuristic",
                }
        except Exception:
            pass
    return check_doh_dns(domain, tld)


def check_rdap(domain: str, tld: str) -> dict[str, Any] | None:
    base = RDAP_OVERRIDES.get(tld, "https://rdap.org/domain/")
    status, final_url, body, _ = http_get(base + domain, headers={"Accept": "application/rdap+json"}, timeout=6.0)
    if status == 0:
        return None
    # rdap.org returns 404 itself when the TLD has no RDAP server -> not authoritative
    if urllib.parse.urlparse(final_url).hostname == "rdap.org" and status == 404:
        return None
    if status == 404:
        return {
            "domain": domain,
            "tld": tld,
            "status": "available",
            "method": "rdap",
            "confidence": "authoritative",
        }
    if status == 200:
        registrar = None
        expires = None
        try:
            data = json.loads(body)
            for ev in data.get("events", []):
                if ev.get("eventAction") == "expiration" and ev.get("eventDate"):
                    expires = str(ev["eventDate"])[:10]
            for ent in data.get("entities", []):
                if "registrar" in (ent.get("roles") or []):
                    vcard = ent.get("vcardArray") or []
                    if len(vcard) > 1:
                        for row in vcard[1]:
                            if row and row[0] == "fn" and len(row) >= 4:
                                registrar = row[3]
        except Exception:
            pass
        res: dict[str, Any] = {
            "domain": domain,
            "tld": tld,
            "status": "taken",
            "method": "rdap",
            "confidence": "authoritative",
        }
        if registrar:
            res["registrar"] = registrar
        if expires:
            res["expires"] = expires
        return res
    return None


def check_doh_dns(domain: str, tld: str) -> dict[str, Any]:
    url = f"https://cloudflare-dns.com/dns-query?name={urllib.parse.quote(domain)}&type=NS"
    status, _, body, _ = http_get(url, headers={"Accept": "application/dns-json"}, timeout=6.0)
    if status == 200:
        try:
            j = json.loads(body)
            rcode = j.get("Status")
            if rcode == 3:
                return {"domain": domain, "tld": tld, "status": "available", "method": "dns-doh", "confidence": "heuristic"}
            if rcode == 0:
                return {"domain": domain, "tld": tld, "status": "taken", "method": "dns-doh", "confidence": "heuristic"}
        except Exception:
            pass
    return {"domain": domain, "tld": tld, "status": "unknown", "method": "none", "confidence": "heuristic"}


def check_single_domain(label: str, tld: str) -> dict[str, Any]:
    domain = f"{label}.{tld}"
    if tld in ("hk", "com.hk"):
        return check_hkirc_dns(domain, tld)
    if tld in WHOIS_SERVERS:
        return check_whois_tld(domain, tld)
    rdap_res = check_rdap(domain, tld)
    if rdap_res is not None:
        return rdap_res
    return check_doh_dns(domain, tld)


def judge_store_hits(name: str, titles: list[str]) -> str:
    n = norm(name)
    if not n:
        return "none"
    for title in titles:
        head = norm(re.split(r"\s[-–—|]\s|:\s", title)[0])
        if head == n:
            return "exact"
    for title in titles:
        if n in norm(title):
            return "similar"
    return "none"


def check_app_store(name: str, country: str) -> dict[str, Any]:
    url = f"https://itunes.apple.com/search?term={urllib.parse.quote(name)}&entity=software&country={country}&limit=10"
    status, _, body, _ = http_get(url, timeout=8.0)
    if status != 200:
        return {"verdict": "error", "hits": [], "error": f"HTTP {status}"}
    try:
        j = json.loads(body)
        hits = [
            {
                "title": r.get("trackName", ""),
                "developer": r.get("artistName", ""),
                "url": r.get("trackViewUrl", ""),
            }
            for r in (j.get("results") or [])[:6]
        ]
        verdict = judge_store_hits(name, [h["title"] for h in hits])
        return {"verdict": verdict, "hits": hits}
    except Exception as e:
        return {"verdict": "error", "hits": [], "error": str(e)}


def check_play_store(name: str, country: str) -> dict[str, Any]:
    """Lightweight Google Play web search parser (no Node/scraper dependency)."""
    url = f"https://play.google.com/store/search?q={urllib.parse.quote(name)}&c=apps&gl={country}&hl=en"
    status, _, body, _ = http_get(url, timeout=8.0)
    if status != 200:
        return {"verdict": "unavailable", "hits": [], "error": f"HTTP {status}"}
    # Extract app titles from Play Store aria-label / title spans best-effort
    raw_titles = re.findall(r'class="DdYX5"[^>]*>([^<]+)<', body)
    if not raw_titles:
        raw_titles = re.findall(r'class="vWM94c"[^>]*>([^<]+)<', body)
    titles = [html.unescape(t.strip()) for t in raw_titles if t.strip()][:8]
    verdict = judge_store_hits(name, titles)
    hits = [{"title": t} for t in titles[:6]]
    return {"verdict": verdict, "hits": hits}


def check_github(name: str, check_repos: bool = True) -> dict[str, Any]:
    slug = to_label(name)
    if not slug:
        return {"handle_status": "unknown", "handle_method": "none", "exact_repo_count": 0, "repo_check_status": "error", "top_repos": []}

    # Always check handle availability via lightweight HEAD (avoids API quota burn)
    head_status, _, _, _ = http_get(f"https://github.com/{slug}", timeout=6.0, method="HEAD")
    if head_status == 404:
        handle_status = "available"
    elif head_status in (200, 301, 302):
        handle_status = "taken"
    else:
        handle_status = "unknown"

    result: dict[str, Any] = {
        "handle_status": handle_status,
        "handle_method": "http-head",
        "exact_repo_count": None,
        "repo_check_status": "skipped",
        "top_repos": [],
    }
    if not check_repos:
        return result

    api_headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        api_headers["Authorization"] = f"Bearer {token}"

    search_url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(slug)}+in:name&sort=stars&order=desc&per_page=20"
    st, _, body, resp_headers = http_get(search_url, headers=api_headers, timeout=8.0)
    if st in (403, 429) and resp_headers.get("x-ratelimit-remaining") == "0":
        result["repo_check_status"] = "rate_limited"
        result["note"] = "Unauthenticated GitHub repo search rate limit reached; set GITHUB_TOKEN or use web search."
        return result
    if st != 200:
        result["repo_check_status"] = f"http_{st}"
        return result

    try:
        j = json.loads(body)
        items = j.get("items") or []
        exact = [
            {
                "full_name": r.get("full_name"),
                "stars": r.get("stargazers_count", 0),
                "url": r.get("html_url"),
            }
            for r in items
            if (r.get("name") or "").lower() == slug
        ]
        result["exact_repo_count"] = len(exact)
        result["repo_check_status"] = "ok"
        result["top_repos"] = exact[:5]
    except Exception as e:
        result["repo_check_status"] = f"parse_error: {e}"
    return result


def build_register_links(name: str) -> dict[str, str]:
    q = urllib.parse.quote(name)
    return {
        "hk_icris": "https://www.e-services.cr.gov.hk/",
        "hk_ipd": "https://esearch.ipd.gov.hk/",
        "wipo": f"https://branddb.wipo.int/en/quicksearch?by=brandName&v={q}&rows=30",
        "tmview": f"https://www.tmdn.org/tmview/#/tmview/results?page=1&pageSize=30&criteria=F&basicSearch={q}",
        "euipo": f"https://euipo.europa.eu/eSearch/#basic/1+1+1+1/50+50+50+50/{q}",
        "dpma": "https://register.dpma.de/DPMAregister/marke/einsteiger",
        "cnipa": "https://wcjs.sbj.cnipa.gov.cn/",
    }


def verify_candidate(
    name: str,
    tlds: list[str],
    countries: list[str],
    check_variants: bool = False,
    check_github_repos: bool = True,
) -> dict[str, Any]:
    label = to_label(name)
    # Run non-.ai TLDs in parallel; run .ai strictly sequentially to prevent NIC.AI rate-limit false positives
    parallel_tlds = [t for t in tlds if t != "ai"]
    domain_map: dict[str, dict[str, Any]] = {}

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        fut_map = {ex.submit(check_single_domain, label, t): t for t in parallel_tlds}
        for fut in concurrent.futures.as_completed(fut_map):
            t = fut_map[fut]
            try:
                domain_map[t] = fut.result()
            except Exception:
                domain_map[t] = {"domain": f"{label}.{t}", "tld": t, "status": "unknown", "method": "error", "confidence": "heuristic"}

    if "ai" in tlds:
        time.sleep(0.35)
        domain_map["ai"] = check_whois_tld(f"{label}.ai", "ai", retries=2, delay=0.4)

    domains = [domain_map[t] for t in tlds if t in domain_map]

    variants: list[dict[str, Any]] = []
    if check_variants and label:
        variant_labels = [f"{label}s", f"get{label}"]
        if "harbour" in label:
            variant_labels.append(label.replace("harbour", "harbor"))
        elif "harbor" in label:
            variant_labels.append(label.replace("harbor", "harbour"))
        for vl in variant_labels:
            variants.append(check_whois_tld(f"{vl}.com", "com", retries=1, delay=0.2))

    stores: dict[str, Any] = {}
    for c in countries:
        ios = check_app_store(name, c)
        android = check_play_store(name, c)
        stores[c] = {
            "ios": ios["verdict"],
            "android": android["verdict"],
            "ios_hits": ios.get("hits", [])[:3],
            "android_hits": android.get("hits", [])[:3],
        }

    github = check_github(name, check_repos=check_github_repos)

    return {
        "name": name,
        "slug": label,
        "domains": domains,
        "variants": variants,
        "stores": stores,
        "github": github,
        "register_links": build_register_links(name),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="ClearCraft Lab unified brand/domain verifier.")
    parser.add_argument("--names", nargs="+", required=True, help="Candidate brand names (up to 25).")
    parser.add_argument("--tlds", nargs="+", default=DEFAULT_TLDS, help="TLDs to check.")
    parser.add_argument("--countries", nargs="+", default=DEFAULT_COUNTRIES, help="App Store/Play countries (default: hk us).")
    parser.add_argument("--variants", action="store_true", help="Also check plural, get-, and UK/US spelling .com variants.")
    parser.add_argument("--no-github-repos", action="store_true", help="Skip GitHub repo search API (still checks @handle via HEAD).")
    parser.add_argument("--out", type=Path, help="Optional output JSON path.")
    args = parser.parse_args()

    names = args.names[:MAX_BATCH]
    results = []
    for idx, n in enumerate(names):
        res = verify_candidate(
            n,
            tlds=args.tlds,
            countries=args.countries,
            check_variants=args.variants,
            check_github_repos=not args.no_github_repos,
        )
        results.append(res)
        # Gentle pacing between candidates to protect sequential .ai WHOIS & GitHub quotas
        if idx < len(names) - 1:
            time.sleep(0.3)

    payload = {
        "verified_at": dt.date.today().isoformat(),
        "tool": "clearcraftlab/hk-geo-skills (hk-geo-brand-namer)",
        "tlds_checked": args.tlds,
        "countries_checked": args.countries,
        "candidates": results,
        "disclaimer": (
            "Authoritative WHOIS/RDAP confirms domain registration state at check time; "
            "HKIRC DNS checks (.hk/.com.hk) are heuristic (registered domains without NS records may appear NXDOMAIN). "
            "Domain, App Store, and GitHub availability do NOT constitute legal trademark or Hong Kong Companies Registry clearance."
        ),
    }

    output_str = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output_str, encoding="utf-8")
        print(f"Wrote verification results for {len(results)} candidate(s) to {args.out}")
    else:
        print(output_str)


if __name__ == "__main__":
    main()
