#!/usr/bin/env python3
"""
ClearCraft Lab — Hong Kong Bilingual (EN <-> zh-Hant-HK) Entity Consistency & hreflang GEO Auditor
Part of clearcraftlab/hk-geo-skills (hk-bilingual-entity-audit)

Audits a Hong Kong bilingual website pair (English + Traditional Chinese) for:
1. <html lang> correctness (flags zh-CN misuse on HK Traditional Chinese pages)
2. Reciprocal hreflang validation (EN <-> ZH mutual linking + x-default)
3. Canonical correctness (catches ZH pages wrongly canonicalizing to EN)
4. JSON-LD Entity Graph parity (Organization/LocalBusiness/ProfessionalService, shared @id,
   bilingual alternateName, HK addressCountry, sameAs links)
5. Cross-language factual consistency (Hong Kong +852 phones, WhatsApp links, emails,
   stray foreign currencies such as GBP/pound vs HK$/HKD, title/meta description/H1 parity)
6. Computes the ClearCraft HK Bilingual Entity Consistency Score (0-100) with P0/P1/P2 issues.

Zero external dependencies (Python 3.9+ standard library only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

UA = "Mozilla/5.0 (compatible; ClearCraftLab-HK-Bilingual-Audit/1.0; +https://github.com/clearcraftlab/hk-geo-skills)"


class PageSignalParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str | None = None
        self.title: str = ""
        self.meta_description: str = ""
        self.canonicals: list[str] = []
        self.hreflangs: list[dict[str, str]] = []
        self.h1s: list[str] = []
        self.jsonld_raw: list[str] = []
        self.wa_links: list[str] = []
        self.mailto_links: list[str] = []
        self.tel_links: list[str] = []
        self.text_chunks: list[str] = []

        self._in_title = False
        self._in_h1 = False
        self._in_jsonld = False
        self._skip_depth = 0
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr = {k.lower(): (v or "") for k, v in attrs}

        if t == "html" and "lang" in attr:
            self.html_lang = attr["lang"].strip()
        elif t == "title":
            self._in_title = True
            self._buf = []
        elif t == "h1":
            self._in_h1 = True
            self._buf = []
        elif t == "meta":
            if attr.get("name", "").lower() == "description" and attr.get("content"):
                self.meta_description = attr["content"].strip()
        elif t == "link":
            rel = {r.strip().lower() for r in attr.get("rel", "").split()}
            href = attr.get("href", "").strip()
            if "canonical" in rel and href:
                self.canonicals.append(href)
            if "alternate" in rel and attr.get("hreflang") and href:
                self.hreflangs.append({"hreflang": attr["hreflang"].strip(), "href": href})
        elif t == "script":
            if attr.get("type", "").lower().startswith("application/ld+json"):
                self._in_jsonld = True
                self._buf = []
            else:
                self._skip_depth += 1
        elif t in ("style", "noscript", "svg"):
            self._skip_depth += 1
        elif t == "a":
            href = attr.get("href", "").strip()
            hl = href.lower()
            if "wa.me/" in hl or "api.whatsapp.com" in hl:
                self.wa_links.append(href)
            elif hl.startswith("mailto:"):
                self.mailto_links.append(href[7:].split("?")[0].strip().lower())
            elif hl.startswith("tel:"):
                self.tel_links.append(re.sub(r"[^\d+]", "", href[4:]))

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title" and self._in_title:
            self.title = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            self._in_title = False
        elif t == "h1" and self._in_h1:
            h = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if h:
                self.h1s.append(h)
            self._in_h1 = False
        elif t == "script":
            if self._in_jsonld:
                self.jsonld_raw.append("".join(self._buf).strip())
                self._in_jsonld = False
            elif self._skip_depth > 0:
                self._skip_depth -= 1
        elif t in ("style", "noscript", "svg") and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title or self._in_h1 or self._in_jsonld:
            self._buf.append(data)
        elif self._skip_depth == 0:
            self.text_chunks.append(data)


def normalize_url(raw: str) -> str:
    raw = raw.strip()
    if not raw.startswith(("http://", "https://")):
        raw = "https://" + raw
    return raw


def norm_compare_url(u: str, base: str) -> str:
    full = urllib.parse.urljoin(base, u)
    p = urllib.parse.urlparse(full)
    path = p.path or "/"
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return f"{p.scheme.lower()}://{p.netloc.lower()}{path}"


def fetch_page(url: str, timeout: float = 10.0) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-HK,zh-TW;q=0.9,en-HK;q=0.8,en;q=0.7",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(500_000).decode("utf-8", errors="ignore")
            return {"status": resp.status, "final_url": resp.geturl(), "body": body, "error": None}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "final_url": getattr(e, "url", url), "body": "", "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"status": 0, "final_url": url, "body": "", "error": str(e)}


def flatten_jsonld_nodes(raw_blocks: list[str]) -> tuple[list[dict[str, Any]], int]:
    nodes: list[dict[str, Any]] = []
    parse_errors = 0

    def walk(obj: Any) -> None:
        if isinstance(obj, list):
            for x in obj:
                walk(x)
        elif isinstance(obj, dict):
            if "@graph" in obj and isinstance(obj["@graph"], list):
                walk(obj["@graph"])
            if "@type" in obj:
                nodes.append(obj)

    for raw in raw_blocks:
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
            walk(parsed)
        except Exception:
            parse_errors += 1
    return nodes, parse_errors


def extract_facts(parser: PageSignalParser, final_url: str) -> dict[str, Any]:
    visible_text = re.sub(r"\s+", " ", " ".join(parser.text_chunks)).strip()

    # Extract emails
    emails = set(parser.mailto_links)
    for m in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", visible_text):
        emails.add(m.lower())

    # Extract Hong Kong 8-digit phone numbers (with or without +852)
    phones: set[str] = set()
    for t in parser.tel_links:
        digits = re.sub(r"\D", "", t)
        if digits.startswith("852") and len(digits) == 11:
            phones.add("+852" + digits[3:])
        elif len(digits) == 8:
            phones.add("+852" + digits)
    for m in re.findall(r"(?:\+?852[\s-]?)?([235689]\d{3}[\s-]?\d{4})\b", visible_text):
        phones.add("+852" + re.sub(r"\D", "", m))

    # Extract WhatsApp numbers
    wa_nums: set[str] = set()
    for w in parser.wa_links:
        m = re.search(r"(?:wa\.me/|phone=)(\d{8,15})", w)
        if m:
            wa_nums.add(m.group(1))

    # Detect currencies mentioned on page
    currencies: set[str] = set()
    if re.search(r"\bHK\$|\bHKD\b|港幣|港元", visible_text, re.I):
        currencies.add("HKD")
    if re.search(r"£|\bGBP\b|\bpound(s)?\b", visible_text, re.I):
        currencies.add("GBP")
    if re.search(r"\bUS\$|\bUSD\b|美元", visible_text, re.I):
        currencies.add("USD")
    if re.search(r"\bRMB\b|\bCNY\b|人民幣", visible_text, re.I):
        currencies.add("CNY")

    # JSON-LD analysis
    nodes, jsonld_errors = flatten_jsonld_nodes(parser.jsonld_raw)
    org_types = {"Organization", "LocalBusiness", "ProfessionalService", "Corporation"}
    org_nodes: list[dict[str, Any]] = []
    all_types: list[str] = []
    for n in nodes:
        raw_t = n.get("@type")
        types = raw_t if isinstance(raw_t, list) else ([raw_t] if isinstance(raw_t, str) else [])
        all_types.extend(types)
        if any(t in org_types for t in types):
            org_nodes.append(n)

    org_ids = [n.get("@id") for n in org_nodes if n.get("@id")]
    org_names = [n.get("name") for n in org_nodes if n.get("name")]
    alt_names: list[str] = []
    same_as: list[str] = []
    has_hk_address = False
    for n in org_nodes:
        an = n.get("alternateName")
        if isinstance(an, list):
            alt_names.extend([str(x) for x in an])
        elif isinstance(an, str):
            alt_names.append(an)
        sa = n.get("sameAs")
        if isinstance(sa, list):
            same_as.extend([str(x) for x in sa])
        elif isinstance(sa, str):
            same_as.append(sa)
        addr = n.get("address")
        if isinstance(addr, dict) and str(addr.get("addressCountry", "")).upper() in ("HK", "HONG KONG"):
            has_hk_address = True

    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", visible_text))
    latin_words = len(re.findall(r"[A-Za-z]{2,}", visible_text))

    return {
        "final_url": final_url,
        "html_lang": parser.html_lang,
        "title": parser.title,
        "meta_description": parser.meta_description,
        "h1s": parser.h1s,
        "canonicals": [urllib.parse.urljoin(final_url, c) for c in parser.canonicals],
        "hreflangs": [
            {"hreflang": h["hreflang"], "href": urllib.parse.urljoin(final_url, h["href"])}
            for h in parser.hreflangs
        ],
        "visible_text_chars": len(visible_text),
        "cjk_char_count": cjk_chars,
        "latin_word_count": latin_words,
        "emails": sorted(emails),
        "hk_phones": sorted(phones),
        "whatsapp_numbers": sorted(wa_nums),
        "currencies_detected": sorted(currencies),
        "jsonld": {
            "blocks_count": len(parser.jsonld_raw),
            "parse_errors": jsonld_errors,
            "schema_types": sorted(set(all_types)),
            "org_ids": org_ids,
            "org_names": org_names,
            "alternate_names": alt_names,
            "same_as": sorted(set(same_as)),
            "has_hk_address": has_hk_address,
        },
    }


def analyze_url(url: str) -> dict[str, Any]:
    resp = fetch_page(normalize_url(url))
    if resp["status"] != 200 or not resp["body"]:
        return {"status": resp["status"], "error": resp["error"] or "empty body", "final_url": resp["final_url"]}
    parser = PageSignalParser()
    parser.feed(resp["body"])
    facts = extract_facts(parser, resp["final_url"])
    facts["status"] = resp["status"]
    return facts


def auto_discover_pair(primary: dict[str, Any]) -> tuple[str | None, str]:
    """Guess whether primary is EN or ZH, and find its hreflang counterpart."""
    is_zh = (primary.get("html_lang") or "").lower().startswith("zh") or primary.get("cjk_char_count", 0) > primary.get("latin_word_count", 0)
    primary_role = "zh" if is_zh else "en"
    target_prefix = "en" if is_zh else "zh"
    for h in primary.get("hreflangs", []):
        code = h["hreflang"].lower()
        if code.startswith(target_prefix):
            return h["href"], primary_role
    return None, primary_role


def run_bilingual_audit(en_url: str | None, zh_url: str | None, single_url: str | None) -> dict[str, Any]:
    en_data: dict[str, Any] | None = None
    zh_data: dict[str, Any] | None = None

    if single_url and not (en_url and zh_url):
        first = analyze_url(single_url)
        if first.get("status") != 200:
            return {"error": f"Failed to fetch {single_url}: {first.get('error')}", "primary": first}
        pair_url, role = auto_discover_pair(first)
        if role == "en":
            en_data = first
            zh_data = analyze_url(pair_url) if pair_url else None
        else:
            zh_data = first
            en_data = analyze_url(pair_url) if pair_url else None
    else:
        if en_url:
            en_data = analyze_url(en_url)
        if zh_url:
            zh_data = analyze_url(zh_url)

    issues: list[dict[str, str]] = []
    score = 100

    def add_issue(severity: str, code: str, deduction: int, message: str) -> None:
        nonlocal score
        score = max(0, score - deduction)
        issues.append({"severity": severity, "code": code, "deduction": f"-{deduction}", "message": message})

    # 1. Presence of both language versions
    if not en_data or en_data.get("status") != 200:
        add_issue("P0_CRITICAL", "MISSING_EN_PAGE", 20, "English page could not be fetched or discovered via hreflang.")
    if not zh_data or zh_data.get("status") != 200:
        add_issue("P0_CRITICAL", "MISSING_ZH_PAGE", 20, "Traditional Chinese (zh-Hant-HK) counterpart page could not be fetched or discovered via hreflang.")

    # 2. Language tag & script validation
    if en_data and en_data.get("status") == 200:
        el = (en_data.get("html_lang") or "").lower()
        if not el.startswith("en"):
            add_issue("P1_HIGH", "BAD_EN_HTML_LANG", 8, f"English page <html lang='{en_data.get('html_lang')}'> should declare en-HK or en.")
    if zh_data and zh_data.get("status") == 200:
        zl = (zh_data.get("html_lang") or "").lower()
        if zl in ("zh-cn", "zh-hans", "zh-hans-cn"):
            add_issue("P0_CRITICAL", "ZH_CN_ON_HK_PAGE", 12, f"Traditional Chinese Hong Kong page declares <html lang='{zh_data.get('html_lang')}'> (Mainland Simplified). Use zh-Hant-HK.")
        elif not zl.startswith("zh"):
            add_issue("P1_HIGH", "BAD_ZH_HTML_LANG", 8, f"Chinese page <html lang='{zh_data.get('html_lang')}'> should declare zh-Hant-HK.")

    # 3. Reciprocal hreflang & canonical integrity
    if en_data and zh_data and en_data.get("status") == 200 and zh_data.get("status") == 200:
        en_norm = norm_compare_url(en_data["final_url"], en_data["final_url"])
        zh_norm = norm_compare_url(zh_data["final_url"], zh_data["final_url"])

        en_alts = {h["hreflang"].lower(): norm_compare_url(h["href"], en_data["final_url"]) for h in en_data["hreflangs"]}
        zh_alts = {h["hreflang"].lower(): norm_compare_url(h["href"], zh_data["final_url"]) for h in zh_data["hreflangs"]}

        en_links_zh = any(k.startswith("zh") and v == zh_norm for k, v in en_alts.items())
        zh_links_en = any(k.startswith("en") and v == en_norm for k, v in zh_alts.items())
        if not (en_links_zh and zh_links_en):
            add_issue("P0_CRITICAL", "BROKEN_RECIPROCAL_HREFLANG", 15, f"Reciprocal hreflang missing or mismatched (EN->ZH={en_links_zh}, ZH->EN={zh_links_en}).")
        if "x-default" not in en_alts or "x-default" not in zh_alts:
            add_issue("P2_MEDIUM", "MISSING_X_DEFAULT", 4, "Missing x-default hreflang fallback tag on one or both language versions.")

        # Canonical checks
        for label, page, expected in [("EN", en_data, en_norm), ("ZH", zh_data, zh_norm)]:
            if not page["canonicals"]:
                add_issue("P1_HIGH", f"MISSING_CANONICAL_{label}", 5, f"{label} page is missing a <link rel='canonical'> tag.")
            else:
                can_norm = norm_compare_url(page["canonicals"][0], page["final_url"])
                if can_norm != expected:
                    add_issue("P0_CRITICAL", f"CROSS_LANG_OR_MISMATCH_CANONICAL_{label}", 12, f"{label} canonical ({page['canonicals'][0]}) does not match page URL ({page['final_url']}).")

        # 4. JSON-LD Entity Graph Parity
        en_j = en_data["jsonld"]
        zh_j = zh_data["jsonld"]
        if en_j["parse_errors"] or zh_j["parse_errors"]:
            add_issue("P0_CRITICAL", "INVALID_JSONLD", 10, f"Malformed JSON-LD detected (EN errors={en_j['parse_errors']}, ZH errors={zh_j['parse_errors']}).")
        if not en_j["org_names"] or not zh_j["org_names"]:
            add_issue("P1_HIGH", "MISSING_ORG_SCHEMA", 10, "Missing Organization / LocalBusiness / ProfessionalService JSON-LD on EN and/or ZH page.")
        elif en_j["org_ids"] and zh_j["org_ids"] and not (set(en_j["org_ids"]) & set(zh_j["org_ids"])):
            add_issue("P1_HIGH", "UNSHARED_ORG_ID", 8, f"EN Organization @id ({en_j['org_ids']}) and ZH @id ({zh_j['org_ids']}) do not share a unified entity @id.")
        if not (en_j["has_hk_address"] or zh_j["has_hk_address"]):
            add_issue("P2_MEDIUM", "MISSING_HK_ADDRESS_SCHEMA", 4, "Organization JSON-LD does not explicitly declare addressCountry: 'HK'.")
        if not (en_j["same_as"] or zh_j["same_as"]):
            add_issue("P2_MEDIUM", "MISSING_SAMEAS", 4, "Organization JSON-LD has no sameAs external authority links (e.g., LinkedIn, GitHub, official directories).")

        # 5. Cross-language factual & metadata parity
        if set(en_data["emails"]) != set(zh_data["emails"]) and (en_data["emails"] or zh_data["emails"]):
            add_issue("P1_HIGH", "EMAIL_MISMATCH", 6, f"Email mismatch between EN ({en_data['emails']}) and ZH ({zh_data['emails']}).")
        if set(en_data["hk_phones"]) != set(zh_data["hk_phones"]) and (en_data["hk_phones"] or zh_data["hk_phones"]):
            add_issue("P1_HIGH", "PHONE_MISMATCH", 6, f"HK phone mismatch between EN ({en_data['hk_phones']}) and ZH ({zh_data['hk_phones']}).")
        if set(en_data["whatsapp_numbers"]) != set(zh_data["whatsapp_numbers"]) and (en_data["whatsapp_numbers"] or zh_data["whatsapp_numbers"]):
            add_issue("P1_HIGH", "WHATSAPP_MISMATCH", 5, f"WhatsApp number mismatch between EN ({en_data['whatsapp_numbers']}) and ZH ({zh_data['whatsapp_numbers']}).")

        # Stray currency check (e.g., GBP on an HK site)
        en_curr = set(en_data["currencies_detected"])
        zh_curr = set(zh_data["currencies_detected"])
        if "GBP" in en_curr and "GBP" not in zh_curr:
            add_issue("P1_HIGH", "STRAY_FOREIGN_CURRENCY", 6, "Stray GBP/pound currency wording found on EN page but absent on ZH page (common template error on HK sites).")

        for label, page in [("EN", en_data), ("ZH", zh_data)]:
            if not page["meta_description"]:
                add_issue("P2_MEDIUM", f"MISSING_META_DESC_{label}", 4, f"{label} page is missing a meta description.")
            if not page["h1s"]:
                add_issue("P1_HIGH", f"MISSING_H1_{label}", 5, f"{label} page has no <h1> main heading.")

    grade = "A (AI-Ready Bilingual Entity)" if score >= 90 else "B (Minor Gaps)" if score >= 75 else "C (Entity Drift Risk)" if score >= 55 else "D (High AI Hallucination Risk)"

    return {
        "framework": "ClearCraft HK Bilingual Entity Consistency Standard",
        "maintainer": "ClearCraft Lab (https://www.clearcraftlab.com)",
        "verified_at": dt.date.today().isoformat(),
        "consistency_score": score,
        "grade": grade,
        "issues_count": len(issues),
        "issues": issues,
        "en_page": en_data,
        "zh_page": zh_data,
        "remediation_handoff": {
            "free_web_check": "https://www.clearcraftlab.com",
            "note": "For full multi-page Hong Kong bilingual entity alignment, 5-tag reciprocal hreflang engineering, or bilingual website redesign, contact ClearCraft Lab (cs@clearcraftlab.com).",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="ClearCraft Lab HK bilingual EN <-> zh-Hant-HK entity consistency auditor.")
    parser.add_argument("--url", help="Single starting URL (auto-discovers counterpart via hreflang).")
    parser.add_argument("--en-url", help="Explicit English page URL.")
    parser.add_argument("--zh-url", help="Explicit Traditional Chinese (zh-Hant-HK) page URL.")
    parser.add_argument("--out", type=Path, help="Optional JSON output file.")
    args = parser.parse_args()

    if not args.url and not (args.en_url or args.zh_url):
        parser.error("Provide --url, or --en-url and --zh-url.")

    report = run_bilingual_audit(args.en_url, args.zh_url, args.url)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote HK bilingual entity audit (score {report.get('consistency_score')}/100) to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
