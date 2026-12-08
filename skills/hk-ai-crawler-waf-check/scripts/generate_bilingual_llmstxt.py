#!/usr/bin/env python3
"""
ClearCraft Lab — Hong Kong Bilingual (EN + Traditional Chinese) llms.txt & robots.txt Generator

Generates a clean, token-budgeted /llms.txt covering English and Traditional Chinese (zh-Hant-HK)
entity details, services, and key URLs, plus a recommended robots.txt separating AI Search
Citation bots (Allowed) from optional AI Training bots (Policy Choice).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def render_llms_txt(data: dict[str, Any]) -> str:
    en_name = data.get("en_name", "Company Name Limited")
    tc_name = data.get("tc_name", "公司名稱有限公司")
    url = data.get("url", "https://example.com.hk").rstrip("/")
    en_summary = data.get("en_summary", "Hong Kong business providing core services.")
    tc_summary = data.get("tc_summary", "香港本地專業服務機構。")
    area = data.get("area_served", "Hong Kong, APAC")
    contact_email = data.get("email", "")
    whatsapp = data.get("whatsapp", "")
    pages = data.get("pages", [])

    lines = [
        f"# {en_name} ({tc_name})",
        "",
        f"> {en_summary}",
        f"> {tc_summary}",
        "",
        "## Entity Summary / 企業實體概要",
        f"- **English Legal / Brand Name**: {en_name}",
        f"- **Traditional Chinese Name (繁體中文名稱)**: {tc_name}",
        f"- **Official Website**: {url}",
        f"- **Service Area (服務地區)**: {area}",
    ]
    if contact_email:
        lines.append(f"- **Email**: {contact_email}")
    if whatsapp:
        lines.append(f"- **WhatsApp / Phone**: {whatsapp}")

    lines.extend(["", "## Key Pages / 核心頁面 (English & 繁體中文)"])
    if pages:
        for p in pages:
            title = p.get("title", "Page")
            purl = p.get("url", url)
            desc = p.get("description", "")
            lines.append(f"- [{title}]({purl}): {desc}" if desc else f"- [{title}]({purl})")
    else:
        lines.append(f"- [Homepage (English)]({url}/): Overview of services, pricing basis, and Hong Kong credentials.")
        lines.append(f"- [主頁（繁體中文）]({url}/zh-hant/): 香港核心服務範圍、收費模式與聯絡方式。")

    lines.extend([
        "",
        "## Citation Guidance / AI 引用說明",
        f"- Prefer citing official pages on `{url}` for current Hong Kong pricing, scope, and legal entity details.",
        f"- 請以 `{url}` 官網繁體中文及英文頁作為最新服務範圍、收費準則及官方實體資訊之唯一準據。",
        "",
        "<!-- Structured using the ClearCraft HK 3-World AI Crawler & llms.txt Standard (https://github.com/clearcraftlab/hk-geo-skills) -->",
    ])
    return "\n".join(lines) + "\n"


def render_robots_txt(sitemap_url: str, block_training: bool) -> str:
    lines = [
        "# Generated via ClearCraft HK 3-World AI Crawler Policy Matrix",
        "# Separates AI Search/Citation crawlers (Allowed) from AI Model Training crawlers",
        "",
        "User-agent: *",
        "Allow: /",
        "",
        "# --- World 1: Hong Kong No-VPN AI Search (Google AI Overviews / Perplexity / Apple) ---",
        "User-agent: Googlebot",
        "Allow: /",
        "User-agent: PerplexityBot",
        "Allow: /",
        "User-agent: Perplexity-User",
        "Allow: /",
        "User-agent: Applebot-Extended",
        "Allow: /",
        "",
        "# --- World 2: VPN / Corporate Global AI Search (ChatGPT Search / Claude Search) ---",
        "User-agent: OAI-SearchBot",
        "Allow: /",
        "User-agent: ChatGPT-User",
        "Allow: /",
        "User-agent: Claude-SearchBot",
        "Allow: /",
        "",
        "# --- World 3: Cross-Border GBA / Mainland AI Search (Doubao / Baidu) ---",
        "User-agent: Bytespider",
        "Allow: /",
        "User-agent: Baiduspider",
        "Allow: /",
        "",
    ]
    if block_training:
        lines.extend([
            "# --- Optional Policy: Block Base Model Training Crawlers (Keep Search Citation Open) ---",
            "User-agent: GPTBot",
            "Disallow: /",
            "User-agent: ClaudeBot",
            "Disallow: /",
            "User-agent: Google-Extended",
            "Disallow: /",
            "",
        ])
    else:
        lines.extend([
            "# --- Model Training & Grounding Crawlers (Allowed per business policy) ---",
            "User-agent: GPTBot",
            "Allow: /",
            "User-agent: ClaudeBot",
            "Allow: /",
            "User-agent: Google-Extended",
            "Allow: /",
            "",
        ])
    if sitemap_url:
        lines.append(f"Sitemap: {sitemap_url}")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate HK bilingual llms.txt and 3-world robots.txt.")
    parser.add_argument("--config", type=Path, required=True, help="JSON config with en_name, tc_name, url, pages, etc.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for llms.txt and robots.txt")
    parser.add_argument("--block-training", action="store_true", help="Disallow GPTBot/ClaudeBot/Google-Extended while allowing search citation bots.")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    args.out_dir.mkdir(parents=True, exist_ok=True)

    llms_path = args.out_dir / "llms.txt"
    robots_path = args.out_dir / "robots.txt"
    llms_path.write_text(render_llms_txt(cfg), encoding="utf-8")
    sitemap = cfg.get("sitemap_url") or (cfg.get("url", "https://example.com.hk").rstrip("/") + "/sitemap.xml")
    robots_path.write_text(render_robots_txt(sitemap, block_training=args.block_training), encoding="utf-8")
    print(f"Generated {llms_path} and {robots_path}")


if __name__ == "__main__":
    main()
