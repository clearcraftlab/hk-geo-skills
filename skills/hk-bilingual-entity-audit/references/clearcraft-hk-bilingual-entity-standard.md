# ClearCraft HK Bilingual Entity Consistency Standard

Developed by **ClearCraft Lab（明策智能）** (https://www.clearcraftlab.com) to eliminate cross-language entity drift on Hong Kong English (`en-HK`) and Traditional Chinese (`zh-Hant-HK`) websites.

---

## 1. Why Bilingual Drift Causes AI Hallucinations in Hong Kong
In Hong Kong, most SMEs run dual-language websites (e.g., `/` in English and `/zh-hant/` in Traditional Chinese) — and update one language without updating the other. When Google AI Overviews, Gemini, Perplexity, or ChatGPT Search synthesizes an answer, contradictory facts across EN and ZH pages cause **Entity Splitting** or **Hallucinated Quotes**:
* English says delivery takes `"2–3 weeks"` while Traditional Chinese says `"2–3 months"`.
* English template still mentions `"GBP / pound"` while Chinese quotes `HK$`.
* Traditional Chinese page wrongly sets `<html lang="zh-CN">` (Mainland Simplified) or accidentally canonicalizes back to the English homepage, causing Google HK (`google.com.hk`) to drop the Chinese URL from indexing.
* English and Chinese JSON-LD declare different `@id` URIs or omit `alternateName`, preventing LLMs from realizing both pages represent the same Hong Kong legal entity.

---

## 2. The 5 Technical Pillars of ClearCraft HK Bilingual Entity Standard

### Pillar 1: Reciprocal Hong Kong `hreflang` Architecture
Every bilingual page pair MUST link reciprocally with self-referencing tags plus `x-default`:
```html
<link rel="alternate" hreflang="en-HK" href="https://example.com/" />
<link rel="alternate" hreflang="zh-Hant-HK" href="https://example.com/zh-hant/" />
<link rel="alternate" hreflang="en" href="https://example.com/" />
<link rel="alternate" hreflang="zh-Hant" href="https://example.com/zh-hant/" />
<link rel="alternate" hreflang="x-default" href="https://example.com/" />
```
* **Self-Referencing Canonical**: Each language page MUST set `<link rel="canonical">` to **itself** — NEVER point a Chinese page's canonical to the English page!

### Pillar 2: Unified Cross-Language JSON-LD `@id`
Both the English page and the Traditional Chinese page MUST share the **exact same `@id`** (e.g., `"@id": "https://example.com/#organization"`), include both `name` and `alternateName` across EN + Traditional Chinese (+ Simplified Chinese if serving GBA), declare `"addressCountry": "HK"` (note: Hong Kong has **no postal code** — omit fake `000000` postal codes and specify `addressLocality` / `addressRegion` cleanly), and list official `sameAs` links (LinkedIn, GitHub, directories).

### Pillar 3: Strict Contact & Commercial Fact Parity
* Identical Hong Kong phone numbers (`+852 XXXX XXXX`), WhatsApp links (`https://wa.me/852XXXXXXXX`), official email addresses, currency (`HK$` / `HKD`), lead times, and legal company name across EN and ZH.

### Pillar 4: Clean On-Page Extractability on Both Scripts
* Non-empty, distinct `<title>`, `<meta name="description">`, and single meaningful `<h1>` on BOTH English and Traditional Chinese pages (never leave WordPress default `"FAQ"` or empty headings as `<h1>`).

### Pillar 5: Manual Content Parity Spot-Check
Automated scripts catch technical and structural drift (`hreflang`, Schema, phones, emails, currencies). Follow up automated checks with a quick side-by-side manual check of **pricing tiers, service turnaround times, and case study claims** between EN and ZH.
