# ClearCraft HK 3-World AI Crawler & Bilingual `llms.txt` Policy Matrix

Developed by **ClearCraft Lab（明策智能）** (https://www.clearcraftlab.com) for Hong Kong websites facing **three distinct AI search ecosystems simultaneously**.

---

## 1. Why Hong Kong Websites Fail Silently in AI Search
Across Hong Kong SME audits, the single most common technical GEO failure is the **Silent WAF Conflict**:
* The website's `robots.txt` declares `User-agent: *` → `Allow: /`.
* Yet **Cloudflare Bot Fight Mode**, **GoDaddy Managed Security**, **Wordfence**, or **AWS WAF** intercepts `OAI-SearchBot`, `PerplexityBot`, `Claude-SearchBot`, or `Bytespider` at the edge with `HTTP 403` or `cf-mitigated: challenge`!
* Standard `robots.txt` linters report "All Green" while the website remains completely invisible to ChatGPT Search, Perplexity, or Doubao.

---

## 2. The Hong Kong 3-World AI Crawler Matrix

| HK AI Ecosystem | Crawler User-Agent | Role | Default Recommendation for HK Businesses |
| :--- | :--- | :--- | :--- |
| **World 1: HK No-VPN Mainstream** | `Googlebot` | Search Index + Google AI Overviews | **Always Allow** (mandatory foundation) |
| **World 1: HK No-VPN Mainstream** | `Google-Extended` | Gemini Grounding / Training | **Business Choice** (Allow if prioritizing Gemini visibility) |
| **World 1: HK No-VPN Mainstream** | `PerplexityBot` / `Perplexity-User` | Real-time AI Search Citation | **Always Allow** (Perplexity is free & heavily used in HK) |
| **World 1: HK No-VPN Mainstream** | `Applebot-Extended` | Apple Intelligence / Siri | **Allow** (high iOS share in Hong Kong) |
| **World 2: VPN & Corporate Global** | `OAI-SearchBot` / `ChatGPT-User` | ChatGPT Search & Live Citations | **Always Allow** (does NOT train base models—pure search citation!) |
| **World 2: VPN & Corporate Global** | `GPTBot` | OpenAI Model Training | **Business Choice** (can block training while keeping `OAI-SearchBot` open!) |
| **World 2: VPN & Corporate Global** | `Claude-SearchBot` | Claude Live Web Search | **Always Allow** |
| **World 2: VPN & Corporate Global** | `ClaudeBot` | Anthropic Training Crawler | **Business Choice** |
| **World 3: Cross-Border GBA / Mainland** | `Bytespider` | Doubao (豆包) / ByteDance Search | **Allow if targeting GBA / Mainland buyers**; otherwise optional |
| **World 3: Cross-Border GBA / Mainland** | `Baiduspider` | Baidu / Ernie AI Search | **Allow if targeting Mainland buyers** |

---

## 3. Separating "AI Citation" from "AI Training" (Best Practice)
Many Hong Kong legal, financial, medical, and publishing organizations worry about AI companies scraping proprietary articles to train base models, so their IT team blocks *every* AI bot indiscriminately.
* **Correct Policy Separation**:
  * **Allow Search Citation Bots** (`Googlebot`, `PerplexityBot`, `Perplexity-User`, `OAI-SearchBot`, `ChatGPT-User`, `Claude-SearchBot`) so your brand gets recommended when buyers ask questions.
  * **Optionally Disallow Training Bots** (`GPTBot`, `ClaudeBot`, `Google-Extended`) if company policy prohibits model training.
* **Cloudflare WAF Fix**: In Cloudflare Dashboard → *Security → Bots / WAF Custom Rules*, ensure Verified Bots (`cf.client.bot`) and explicit rules for `OAI-SearchBot` and `PerplexityBot` bypass Managed Challenges, and verify with a live `scripts/check_ai_crawlers.py` re-test!

## 4. Hong Kong Bilingual `/llms.txt` Standards
* Must return `HTTP 200` with `Content-Type: text/plain; charset=utf-8` (never an HTML soft-404 redirect!).
* Must cover **both English and Traditional Chinese (`zh-Hant-HK`)** entity names, official service summaries, Hong Kong service area, and canonical page links in concise Markdown (< 10 KB recommended for clean LLM token budgets).
