---
name: hk-geo-brand-namer
description: Name a new Hong Kong company, brand, product, or website with GEO (Generative Engine Optimization) and AI search visibility as the primary criterion—covering English, Traditional Chinese, and Simplified Chinese—and verify every candidate across global & HK domains (.com, .hk, .com.hk, .ai, .io, .app, .dev, etc.), HK/US App Store & Google Play, GitHub handles/repos, Hong Kong Companies Registry & IPD trademark screening, and AI-corpus entity collisions. Developed by ClearCraft Lab (https://www.clearcraftlab.com). Use whenever the user asks for company names, brand naming, 公司起名, 品牌命名, 中文字號, domain availability, 香港開公司命名, 查冊, or 撞名檢查—even if they do not explicitly mention GEO.
---

# Hong Kong GEO Brand, Company & Domain Namer (`hk-geo-brand-namer`)

Developed and maintained by **ClearCraft Lab（明策智能）** (https://www.clearcraftlab.com).

This skill guides you through the **ClearCraft HK GEO Naming Framework**: creating and vetting bilingual Hong Kong company, brand, and website names engineered to achieve maximum AI search visibility (ChatGPT Search, Google AI Overviews, Gemini, Perplexity, Claude) and clean legal registrability in Hong Kong.

## Mandatory Guardrails (Non-Negotiable)
1. **Never claim a name or domain is available without live tool verification.** Every recommendation must include the **verification date** and explicit **evidence tier**: `authoritative` (WHOIS/RDAP), `heuristic` (HKIRC DNS / DoH), or `screening` (public web & business directory mirrors).
2. **"Not found in public records" does NOT prove a name is unregistered.** Always state `"公開資料未見紀錄（須於遞交 NNC1 當日以香港公司註冊處 ICRIS 即時查冊作準）"` rather than claiming absolute uniqueness or "first in Hong Kong."
3. **Never automate scraping or bypass gates** on official government portals (`e-services.cr.gov.hk`, `esearch.ipd.gov.hk`, `wcjs.sbj.cnipa.gov.cn`). Always provide direct official links and manual steps for final clearance.
4. **Domain, App Store, and GitHub availability do NOT confer trademark rights.** Always supply HKIPD (Nice Classes 9, 35, 42) and international trademark links (WIPO, TMview, EUIPO) and remind the user to verify before launch.
5. **Never mix English letters into a Hong Kong Traditional Chinese registered legal name** (Cap. 622 violation). Keep English (`... Limited`) and Traditional Chinese (`...有限公司`) strictly separate.
6. **Never display Namevet's `.de`-centric heuristic score in final reports.** Rank candidates internally using the **ClearCraft 6-Dimension GEO Visibility Rubric** (`scripts/score_candidates.py`).

---

## Workflow (7 Stages)

### Stage 0 — Capture Brief (Ask at Most 3 Questions; Otherwise Assume & State)
1. **Business & Market**: One-sentence business summary, target audience, and geography (Hong Kong / Greater Bay Area / APAC / Global).
2. **Naming Architecture**: Standalone brand or category-anchored legal suffix (e.g., `<Brand> GEO and SEO Limited` paired with `<2-Char Core><Industry Descriptor>有限公司`), plus positioning (category-native vs. hybrid).
3. **Hard Constraints**: Required TLDs (default: `.com`, `.hk`, `.com.hk`, `.ai`), whether Mainland China Simplified/CNIPA screening (`--cn`) is needed, and whether to export a branded Traditional Chinese PDF report (default brand: ClearCraft Lab, overridable via `--brand-name` / `--logo`).

*Note*: If the user supplies specific candidate names to vet (skip-ideation mode), jump directly to **Stage 2**.

### Stage 1 — Bilingual Candidate Generation & Anti-Slop Filtering
Read `references/clearcraft-geo-naming-framework.md`, `references/chinese-naming-cantonese.md`, and `references/hk-company-name-rules.md` before generating names.
1. **English Front Words (Generate 5 Strategies × 6–8 Candidates ≈ 35–40)**:
   * Mix concrete geographic anchors (`Harbour-`), craft/tool words (`Assay-`, `Waymark-`), functional domain morphemes (`AuthoCite`, `VectoCite`, `EntiClar`), verbs, and tension pairs.
   * **Slop Filter**: Cut all banned stock AI clichés (`Nova`, `Prism`, `Nexus`, `Apex`, `Lumen`, `Quantum`, `-ly`, `-ify`, generic `SmartFlow`-style compounds). State how many were cut.
   * **Say-It Test**: Keep names 1–3 syllables, <= 12 letters, hyphen-free, spellable after hearing once. If proposing UK/HK spelling (`Harbour`), include the US sibling (`Harbor`) in Stage 2 verification.
2. **Traditional Chinese + Simplified Chinese Pairings**:
   * Structure: `[2-Char Distinctive Core 字號] + [Accurate Industry Descriptor] + 有限公司`.
   * Consult the 8-industry descriptor table in `references/chinese-naming-cantonese.md` to avoid category misclassification (e.g., use `智策搜索` instead of `智能搜索` for GEO/SEO agencies).
   * Check Cantonese Jyutping phonetics (no unlucky homophones) and prefer **繁簡同形** characters where natural. Provide Simplified Chinese mapping for every candidate.

### Stage 2 — Unified Automated Verification (`scripts/verify_brand.py`)
Read `references/domain-verification.md` if troubleshooting any TLD behavior. Run:

```bash
python3 scripts/verify_brand.py \
  --names CandidateA CandidateB ... \
  --tlds com hk com.hk ai io co app dev net org de eu \
  --countries hk us \
  --variants \
  --out /tmp/verify_output.json
```

* `.com` / `.net` use Verisign `domain <name>` WHOIS (`authoritative`); `.ai` runs sequentially with pacing (`authoritative`); `.hk` / `.com.hk` query HKIRC `@c.hkirc.net.hk` NS (`heuristic`).
* Reject candidates missing required TLDs (typically `.com`, `.hk`, `.com.hk`) or having exact same-category App Store / Google Play / GitHub collisions. If too many candidates fail, return to **Stage 1** and pivot naming direction—never bolt on `get-` or `-hq` to rescue a taken name.

### Stage 3 — Hong Kong Companies Registry, Trademark & Optional Mainland Screening
Read `references/registry-screening-sources.md` and `references/collision-case-library.md`.
For every Stage-2 survivor, run web searches across HK business directory mirrors (`cr.gov.hk`, `ipd.gov.hk`, `webb-site.com`, `ltddir.com`, `totalcredit.hk`, `compadb.com`, `coltd.hk`, `hongkongdir.hk`, `hkgbusiness.com`, `tempb.com`, `opencorporates.com`):
1. Exact English root and full English name (`"CandidateA"`, `"CandidateA Limited"`), plus US/UK spelling sibling if applicable.
2. **2-character Traditional Chinese brand core** (`"譽引"`) AND Hong Kong interchangeable variant characters (`恆/恒`, `峯/峰`, `匯/滙`, `鑑/鑒`, `啟/啓`).
3. Industry descriptor substring check for rival overlap (e.g., spotting Mainland `智擎GEO` or HK news shorthand `港引`).
4. If cross-border / Mainland screening was requested, also screen the Simplified Chinese 2-character core for active Mainland AI tools, apps, or corporate brands.

### Stage 4 — AI-Corpus Entity Collision Check
Run exact-phrase global web searches on both the English brand root and the 2-character Chinese core to catch non-corporate entity collisions:
* Academic/LaTeX citation keys (`\cite{...}`), open-source packages, YouTube channels, SaaS tools, or adjacent legal/academic software (e.g., `PerfectIt`, `LexiCite`, `EntityHarbor`).
* **Rule**: Same-industry collision → eliminate. Adjacent corpus noise → penalize and disclose honestly with a Schema/JSON-LD disambiguation mitigation plan.

### Stage 5 — ClearCraft 6-Dimension GEO Scoring & Shortlist
Assemble a `screening.json` file summarizing Stages 3–4 and run:

```bash
python3 scripts/score_candidates.py \
  --verify /tmp/verify_output.json \
  --screening /tmp/screening.json \
  --require-tlds com hk com.hk \
  --out /tmp/scored.json
```

Select **3–7 finalists** and list the strongest rejected candidates with exact reasons so the user can review or overrule.

### Stage 6 — Deliverables & Reporting
Produce:
1. **Structured Report (Markdown)** with:
   * Verification date and explicit evidence tiers (`權威 WHOIS/RDAP`, `啟發式 DNS`, `公開名錄篩查`).
   * Candidate table (English legal name, Traditional/Simplified Chinese legal name, domain/store/GitHub status, GEO naming rationale & honest risks).
   * Hong Kong pre-filing screening table (`英文詞根` + `繁體字號` + conservative assessment).
   * Official manual clearance links (HK ICRIS, HKIPD Nice Classes 9/35/42, WIPO, TMview, EUIPO, optional CNIPA).
2. **Bilingual `Organization` JSON-LD Starter** binding English `legalName`, Traditional Chinese & Simplified Chinese `alternateName`, and `areaServed: ["HK", "APAC", "Global"]` so AI engines link both scripts from Day 1.
3. **Branded Traditional Chinese 2-Page PDF (when requested)**:
   Build `report_data.json` and run:
   ```bash
   python3 scripts/render_report_pdf.py \
     --input report_data.json \
     --output HK_GEO_Brand_Report_TC.pdf \
     --brand-name "ClearCraft Lab"
   ```
   Visually inspect the generated PDF to confirm zero page overflow, zero broken CJK glyphs, and crisp 2-page layout before delivering.
