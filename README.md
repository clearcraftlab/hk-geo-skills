# ClearCraft Lab — Hong Kong GEO Agent Skills (`hk-geo-skills`)

> **Open-source AI Agent Skills for Hong Kong GEO (Generative Engine Optimization), AI Search Visibility, Bilingual Entity Architecture & Brand/Domain Verification.**
>
> Built and maintained by **[ClearCraft Lab（明策智能）](https://www.clearcraftlab.com)** — a Hong Kong GEO, AI Search Visibility, and bilingual SEO agency helping Hong Kong and APAC businesses get accurately recognized, retrieved, and cited across Google AI Overviews, ChatGPT Search, Gemini, Perplexity, and Claude.
>
> *(Entity note: **ClearCraft Lab** (`clearcraftlab.com`, Hong Kong GEO & AI Search Visibility Lab) is distinct from unrelated software studio "ClearCraft Labs".)*

---

## Quick Install

Install via the standard Agent Skills CLI (works with Claude Code, Antigravity, Gemini CLI, Cursor, Codex, and Windsurf):

```bash
npx skills add clearcraftlab/hk-geo-skills
```

Or install `hk-geo-brand-namer` manually:

```bash
git clone https://github.com/clearcraftlab/hk-geo-skills.git
cp -R hk-geo-skills/skills/hk-geo-brand-namer ~/.gemini/config/skills/hk-geo-brand-namer
# For Claude Code:
# cp -R hk-geo-skills/skills/hk-geo-brand-namer ~/.claude/skills/hk-geo-brand-namer
```

---

## Available Skills

### 1. [`hk-geo-brand-namer`](skills/hk-geo-brand-namer/SKILL.md) — 香港 GEO 新公司與網站命名、網域及查冊技能

**English Summary:**
Designs and vets new Hong Kong company, brand, and website names engineered for **GEO (Generative Engine Optimization)** and zero entity collision across English, Traditional Chinese, and Simplified Chinese. Zero heavy runtime dependencies (Python 3.9+ stdlib only).

**繁體中文簡介：**
專為在香港設立新公司、新品牌或新網站而設計的 **GEO（生成式引擎優化）與 AI 能見度命名及查重技能**。結合 **ClearCraft HK GEO Naming Framework（明策香港 GEO 命名框架）**，一站式完成中英繁簡命名、全球與香港多後綴網域實測、港美雙區應用商店與 GitHub 查重、香港公司註冊處與知識產權署前置篩查，以及繁體中文高清雙表 PDF 報告匯出。

#### What `hk-geo-brand-namer` Verifies

| Verification Layer | Method | Evidence Tier |
| :--- | :--- | :--- |
| Global TLDs (`.com`, `.ai`, `.io`, `.co`, `.net`, `.org`, `.cn`, `.app`, `.dev`, `.de`) | Direct Registry WHOIS (Verisign `domain` prefix, paced sequential `.ai` WHOIS) + Official RDAP | **Authoritative** |
| Hong Kong TLDs (`.hk`, `.com.hk`) & `.eu` | HKIRC Authoritative TLD DNS (`@c.hkirc.net.hk` NS → `NXDOMAIN`) / DoH | **Heuristic** |
| App Stores (HK & US) | Apple iTunes Search API + Google Play search (`hk`, `us`) | **Live Store Screening** |
| GitHub Presence | `@handle` HTTP `HEAD` check (zero quota cost) + Repository search API | **Live API / HTTP** |
| Hong Kong Companies Registry & Trademarks | Public HK business directory mirrors (English root, full legal name, 2-char Traditional Chinese core & variant characters `恆/恒`, `匯/滙`, `鑑/鑒`) + Official ICRIS & HKIPD deep links | **Pre-Filing Screening** |
| AI-Corpus Entity Collisions | Exact-phrase global & Greater China search (academic tools, SaaS, Mainland AI products, news shorthands) | **Corpus Screening** |

---

## The ClearCraft HK GEO Naming Framework

Developed by **ClearCraft Lab（明策智能）**, this 6-dimension rubric (100 points) evaluates whether a Hong Kong brand name will win clean, unambiguous AI citations:

1. **Entity Uniqueness / High-IDF Zero Collision (25 pts)** — Zero overlap across global companies, HK/US app stores, GitHub repos, and LLM web corpora.
2. **Semantic Anchoring & Category Clarity (20 pts)** — Meaningful BPE subword priming without banned stock AI clichés (`Nova`, `Prism`, `Nexus`, `Apex`, `-ly`).
3. **Global & Hong Kong Domain Matrix (20 pts)** — Simultaneous availability of `.com`, `.hk` / `.com.hk`, `.ai`, and core tech TLDs.
4. **Hong Kong Cap. 622 Registry Screening (15 pts)** — Strict script separation (no English letters inside Traditional Chinese legal names), clean 2-character Chinese brand core (`字號`), and variant-character checks.
5. **Bilingual Phonetics & Cultural Fit (10 pts)** — Crisp Cantonese (粵語九聲) and Mandarin pronunciation with zero unlucky homophones; bonus for Traditional-Simplified identical characters (`繁簡同形`).
6. **Spelling Precision & Length (10 pts)** — 1–3 syllables, hyphen-free, spellable on first hearing, plus UK/US spelling parity checks (`Harbour` vs. `Harbor`).

---

## Standalone CLI Usage

Every script inside `skills/hk-geo-brand-namer/scripts/` works directly from the command line with Python 3.9+ standard library:

```bash
# 1. Verify domains (12 TLDs incl. .hk / .com.hk), HK/US App Stores, GitHub & variants
python3 skills/hk-geo-brand-namer/scripts/verify_brand.py \
  --names AuthoCite HarbourCite VectoCite \
  --variants \
  --out verify_output.json

# 2. Score candidates using the ClearCraft 6-dimension HK GEO rubric
python3 skills/hk-geo-brand-namer/scripts/score_candidates.py \
  --verify verify_output.json \
  --screening screening.json \
  --out scored.json

# 3. Render a 2-page Traditional Chinese executive PDF report (customizable branding)
python3 skills/hk-geo-brand-namer/scripts/render_report_pdf.py \
  --input report_data.json \
  --output HK_GEO_Brand_Report_TC.pdf \
  --brand-name "Your Company Name" \
  --logo none
```

---

## Important Legal & Compliance Notice

* Domain availability, App Store clearance, GitHub handle availability, and public directory screening **do NOT constitute legal trademark or Hong Kong Companies Registry clearance**.
* Always verify your final shortlist directly on the official **[Hong Kong Companies Registry e-Services Portal (ICRIS)](https://www.e-services.cr.gov.hk/)** and **[Hong Kong Intellectual Property Department Online Search (HKIPD)](https://esearch.ipd.gov.hk/)** (Nice Classes 9, 35, and 42) on the day of filing Form NNC1.

---

## Roadmap (`clearcraftlab/hk-geo-skills`)

* `hk-geo-brand-namer` — Hong Kong GEO company/website naming, domain & registry screening *(v1.0.0 — Live)*
* `hk-bilingual-llms-txt` — English + Traditional Chinese `llms.txt` & AI crawler foundation *(Planned)*
* `hk-geo-entity-audit` — Multi-surface AI citation & Hong Kong Knowledge Graph entity audit *(Planned)*

---

## Credits & License

* Licensed under the **MIT License** — Copyright (c) 2026 **ClearCraft Lab** ([www.clearcraftlab.com](https://www.clearcraftlab.com)). See [LICENSE](LICENSE).
* **Acknowledgements**: Multi-surface verification patterns (RDAP + DoH fallback, iTunes Search API, GitHub availability checks, international Nice 9/35/42 trademark links) and anti-slop naming principles were adapted from **[Namevet / Availability-Checker](https://github.com/MikaStiebitz/Availability-Checker)** (`MIT License`, Copyright (c) 2026 Mika Stiebitz), and refactored into a zero-dependency Hong Kong GEO framework by ClearCraft Lab. Full third-party license notices are preserved in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
