# ClearCraft Lab — Hong Kong GEO Agent Skills (`hk-geo-skills`)

> **Open-source AI Agent Skills for Hong Kong GEO (Generative Engine Optimization), AI Search Visibility, Bilingual Entity Architecture, and AI Crawler Diagnostics.**
>
> Built and maintained by **[ClearCraft Lab（明策智能）](https://www.clearcraftlab.com)** — a Hong Kong GEO, AI Search Visibility, and bilingual SEO agency helping Hong Kong and APAC businesses get accurately recognized, retrieved, and cited across **Google AI Overviews, Gemini, Perplexity, ChatGPT Search, Claude, and Mainland Doubao (豆包)**.
>
> *(Entity note: **ClearCraft Lab** (`clearcraftlab.com`, Hong Kong GEO & AI Search Visibility Lab) is distinct from unrelated software studio "ClearCraft Labs".)*

> **Official v1.2.0 Release Guide & Methodology**: **[繁體中文專文（香港官網）](https://www.clearcraftlab.com/insights/hk-geo-skills-open-source)** · **[English Launch Guide](https://www.clearcraftlab.com/en/insights/hk-geo-skills-open-source)**
>
> **Not using CLI or AI Coding Agents?**
> Try our free no-install online diagnostic (**[FreeGEO](https://www.clearcraftlab.com/geoscore)**) or request a Hong Kong bilingual GEO & website audit directly at **[www.clearcraftlab.com](https://www.clearcraftlab.com)**.

---

## Quick Install

Install all three Hong Kong GEO skills in one command (works with Claude Code, Antigravity, Gemini CLI, Cursor, Codex, and Windsurf):

```bash
npx skills add clearcraftlab/hk-geo-skills
```

Or install individual skills manually:

```bash
git clone https://github.com/clearcraftlab/hk-geo-skills.git
cp -R hk-geo-skills/skills/* ~/.gemini/config/skills/
# For Claude Code:
# cp -R hk-geo-skills/skills/* ~/.claude/skills/
```

---

## Included Hong Kong GEO Skills (`v1.2.0`)

Every skill runs on **Python 3.9+ standard library (zero external dependencies)** and encodes a named **ClearCraft Lab Hong Kong GEO Standard**:

| Skill | Named ClearCraft Standard | Core Hong Kong Problem Solved | Zero-Dependency CLI Scripts |
| :--- | :--- | :--- | :--- |
| **[`hk-geo-brand-namer`](skills/hk-geo-brand-namer/SKILL.md)** | **ClearCraft HK GEO Naming Framework** | Bilingual EN / 繁體 / 簡體 naming, `.com/.hk/.com.hk/.ai` verification, HK/US App Stores, GitHub, Cap. 622 screening, Cantonese phonetics & 2-page TC PDF reports | `verify_brand.py`<br>`score_candidates.py`<br>`render_report_pdf.py` |
| **[`hk-ai-crawler-waf-check`](skills/hk-ai-crawler-waf-check/SKILL.md)** | **ClearCraft HK 3-World AI Crawler & `llms.txt` Policy Matrix** | Detects silent Cloudflare/WAF 403 & Challenge blocks across all 3 HK AI worlds (**Google/Gemini & Perplexity**, **VPN ChatGPT & Claude**, **GBA Doubao `Bytespider`**), audits `/llms.txt`, and generates bilingual `llms.txt` + citation-vs-training `robots.txt` | `check_ai_crawlers.py`<br>`generate_bilingual_llmstxt.py` |
| **[`hk-bilingual-entity-audit`](skills/hk-bilingual-entity-audit/SKILL.md)** | **ClearCraft HK Bilingual Entity Consistency Standard** | Audits `en-HK` ↔ `zh-Hant-HK` bilingual sites for broken reciprocal `hreflang`, wrong `zh-CN` lang tags, cross-language canonical bugs, unshared JSON-LD `@id`, stray currencies (`GBP` vs `HK$`), and `+852` phone/WhatsApp/email drift | `audit_bilingual_entity.py` |

---

## Why Hong Kong Needs Dedicated GEO Skills

Most open-source GEO repositories target either **monolingual English markets** or **Mainland Simplified Chinese markets**. Hong Kong businesses operate at a unique intersection:

1. **Three Simultaneous AI Search Worlds**: No-VPN mainstream (**Google AI Overviews / Gemini / Perplexity**), VPN & international corporate (**ChatGPT Search / Claude**), and Cross-Border GBA (**Doubao / DeepSeek / Baidu**).
2. **Bilingual Entity Parity (`en-HK` ↔ `zh-Hant-HK`)**: Contradictions between English and Traditional Chinese pages—or broken reciprocal `hreflang`—cause AI search engines to split entities or hallucinate wrong pricing and turnaround times.
3. **Hong Kong Statutory & Infrastructure Quirks**: `whois.hkirc.hk` blank port-43 outputs, Cloudflare silent WAF blocks on `OAI-SearchBot`/`PerplexityBot`, Cap. 622 strict no-mixing script rules, Hong Kong addresses without postal codes, and Cantonese homophone considerations.

---

## Standalone CLI Quickstart

```bash
# 1. Vet a new Hong Kong company name & domains (12 TLDs incl. .hk / .com.hk)
python3 skills/hk-geo-brand-namer/scripts/verify_brand.py \
  --names AuthoCite HarbourCite \
  --variants \
  --out verify_output.json

# 2. Check if Cloudflare/WAF silently blocks Google, Perplexity, ChatGPT, Claude, or Doubao
python3 skills/hk-ai-crawler-waf-check/scripts/check_ai_crawlers.py \
  --url https://www.clearcraftlab.com \
  --out crawler_audit.json

# 3. Audit Hong Kong English <-> Traditional Chinese entity & hreflang consistency
python3 skills/hk-bilingual-entity-audit/scripts/audit_bilingual_entity.py \
  --url https://www.clearcraftlab.com \
  --out bilingual_audit.json
```

---

## Roadmap (`clearcraftlab/hk-geo-skills`)

* `hk-geo-brand-namer` — Hong Kong GEO brand/company naming, domain & Cap. 622 screening *(Live — v1.0.0)*
* `hk-ai-crawler-waf-check` — HK 3-World AI crawler, Cloudflare WAF & bilingual `llms.txt` diagnostics *(Live — v1.2.0)*
* `hk-bilingual-entity-audit` — HK `en-HK` ↔ `zh-Hant-HK` entity parity, `hreflang` & JSON-LD auditor *(Live — v1.2.0)*
* `hk-tri-lang-prompt-mapper` — Hong Kong English / Traditional Chinese / Cantonese / GBA Simplified AI buyer prompt matrix *(Planned)*

---

## Official Guides & Bidirectional References (`www.clearcraftlab.com`)

* **v1.2.0 Open-Source Release & Framework Walkthrough**: [繁體中文版](https://www.clearcraftlab.com/insights/hk-geo-skills-open-source) · [English Edition](https://www.clearcraftlab.com/en/insights/hk-geo-skills-open-source)
* **Hong Kong AI Crawler & Content Controls Guide**: [繁體中文版](https://www.clearcraftlab.com/insights/ai-crawler-content-controls) · [English Edition](https://www.clearcraftlab.com/en/insights/ai-crawler-content-controls)
* **8-Point Hong Kong Brand Entity Alignment Guide**: [繁體中文版](https://www.clearcraftlab.com/insights/ai-search-brand-identity-hong-kong) · [English Edition](https://www.clearcraftlab.com/en/insights/ai-search-brand-identity-hong-kong)
* **Free Online Technical Checker & Machine-Readable Index**: [FreeGEO](https://www.clearcraftlab.com/geoscore) · [`/llms.txt`](https://www.clearcraftlab.com/llms.txt)

---

## Important Legal & Compliance Notice

* Automated WHOIS/DNS checks, App Store / GitHub checks, and public directory screening **do NOT constitute official legal trademark or Hong Kong Companies Registry clearance**. Always confirm directly via **[Hong Kong Companies Registry e-Services (ICRIS)](https://www.e-services.cr.gov.hk/)** and **[HKIPD Trade Mark Search](https://esearch.ipd.gov.hk/)** (Nice Classes 9, 35, and 42) before filing.
* Crawler probes are strictly observational (`GET` with standard declared bot User-Agents) and never bypass WAF challenges or CAPTCHAs.

---

## Credits & License

* Licensed under the **MIT License** — Copyright (c) 2026 **[ClearCraft Lab（明策智能）](https://www.clearcraftlab.com)**. See [LICENSE](LICENSE).
* **Acknowledgements**: Domain/store/GitHub verification patterns and anti-slop naming rules in `hk-geo-brand-namer` were adapted from **[Namevet / Availability-Checker](https://github.com/MikaStiebitz/Availability-Checker)** (`MIT License`, Copyright (c) 2026 Mika Stiebitz). Full notices are preserved in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
* **Need full-site Hong Kong GEO diagnostics, bilingual website redesign, or multi-surface AI citation tracking?** Visit **[www.clearcraftlab.com](https://www.clearcraftlab.com)** or email `cs@clearcraftlab.com`.
