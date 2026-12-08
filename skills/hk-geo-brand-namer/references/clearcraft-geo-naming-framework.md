# ClearCraft HK GEO Naming Framework

Developed by **ClearCraft Lab（明策智能）** (https://www.clearcraftlab.com) for Hong Kong companies, brands, and websites that need to be **unambiguously recognized, retrieved, and cited by generative AI engines** (ChatGPT Search, Google AI Overviews, Gemini, Perplexity, Claude, and Bing Copilot) as well as traditional Google HK (`google.com.hk`) search.

---

## 1. Core Thesis: The "High-IDF + Semantic Anchor" Sweet Spot
Generic dictionary names (e.g., *Apex Digital*, *Harbour SEO*, *環球數碼*) fail in the GEO era due to **Entity Ambiguity**: in dense vector search and hybrid RAG pipelines, common words collide with thousands of unrelated global entities, diluting citations. Conversely, arbitrary gibberish has zero pretrained semantic gravity.

A GEO-native brand name combines two properties:
1. **Maximal IDF (Zero Entity Collision)**: The complete brand token has zero pre-existing corporate, app, repository, or media collisions across Hong Kong and global web corpora. Once launched with consistent `Organization` JSON-LD, 100% of web co-occurrences belong uniquely to your company.
2. **BPE Subword Semantic Priming**: Modern LLMs split compound proper nouns into subword tokens (Byte-Pair Encoding / SentencePiece). When a coined name splits cleanly into high-signal domain morphemes (e.g., `Autho` + `Cite`, `Harbour` + `Cite`, `Vecto` + `Cite`, `Enti` + `Clar`, `Waymark` + `Cite`), its subword embeddings naturally sit close to the target category from Day 1.
3. **Bilingual `sameAs` Parity**: In Hong Kong, users prompt AI in English, Traditional Chinese, Cantonese phrasing, and Simplified Chinese. Pairing a zero-collision English name with a distinctive 2-character Traditional Chinese brand core (`字號`) + accurate Chinese industry descriptor creates a 1-to-1 multilingual Knowledge Graph node.

---

## 2. Reconciling `creative-naming` Anti-Slop Rules with GEO Morphemes
This skill adapts the anti-slop discipline from Mika Stiebitz's `creative-naming` (MIT) and reconciles it with GEO engineering:

### Strictly Banned (Always Cut)
* **Stock AI-cliché inspirational words**: `Nova`, `Lumen`, `Luma`, `Zenith`, `Apex`, `Nexus`, `Vertex`, `Quantum`, `Fusion`, `Synergy`, `Pulse`, `Flux`, `Aura`, `Orbit`, `Echo`, `Atlas`, `Sage`, `Prism`, `Spark`, `Bloom`, `Forge`, `Beacon`, `Catalyst`, `Elevate`, `Vivid`.
* **Generic startup suffixes/prefixes** bolted onto taken names: `-ly`, `-ify`, `-hub`, `-labs`, `-ware`, `-tech`, `-hq`, `-kit`, `get-`, `try-`, `use-`, `my-`.
* **Empty laudatory adjective + noun mashups** with weak trademark distinctiveness: `SmartFlow`, `BrightLoop`, `ClearPath`, `SwiftBase` (note: even when `PerfectCite` is clean on domains, flag `Perfect` honestly as a laudatory adjective with weaker trademark distinctiveness and academic cite-checking corpus noise!).
* **Vowel-dropping gimmicks**: `Handlr`, `Rankr`, `Citely`.

### Allowed GEO Craft Strategies (Generate Across >= 5 Strategies)
1. **Concrete Place / Geographic Anchor**: `HarbourCite` (HK British spelling `Harbour` + concrete verb `Cite`; always check US spelling `Harbor` too).
2. **Foreign Craft Word / Physical Tool**: `AssayCite` (metallurgical assaying for ground-truth verification), `WaymarkCite` (physical navigation marker).
3. **Functional GEO / Domain Morpheme Compounds**: Allowed **only** when every sub-token carries concrete domain meaning (`Autho` + `Cite`, `Vecto` + `Cite`, `Enti` + `Clar`, `Schema` + `Cite`), NOT empty pseudo-Latin fillers (`-ora`, `-ia`, `-vio`). If a `-ix`/`-ex` suffix is ever used, flag it transparently in the rationale.
4. **Category-Anchored Legal Suffix Architecture**: Keep the primary domain short and distinctive (`authocite.com`), while binding the category explicitly in the Hong Kong legal English name (`AuthoCite GEO and SEO Limited`) and matching pure Traditional Chinese name (`譽引智策搜索有限公司`). This feeds LLMs an explicit `(Brand, is_a, Category)` triple on every footer, invoice, directory, and PR wire.
5. **Verb / Tension Pair**: Short, punchy real English action words or surprising two-word pairings that survive the **Say-It Test** (1–3 syllables, spellable after hearing once, zero homophone hazards).

---

## 3. ClearCraft 6-Dimension GEO Visibility Rubric (100 Points Total)

Implemented deterministically in `scripts/score_candidates.py` (replaces Namevet's `.de`-centric heuristic; never output Namevet's score in client reports):

| Dimension | Max Points | Scoring Criteria |
| :--- | :---: | :--- |
| **1. Entity Uniqueness (High-IDF Zero Collision)** | **25** | 0 competing global companies, apps (HK/US), GitHub repos, or AI-corpus collisions = 25; cross-industry minor hit = 15; same-industry or academic/software noise = 5–10; direct collision = 0 (eliminate). |
| **2. Semantic Anchoring & Category Clarity** | **20** | Clean BPE subword priming + strong category fit without banned slop words = 20; clear craft metaphor = 16–18; weak/ambiguous or laudatory adjective = 8–12. |
| **3. Global & Hong Kong Domain Matrix** | **20** | `.com` (8 pts) + `.hk`/`.com.hk` (6 pts) + `.ai` (4 pts) + `.io`/`.app`/`.dev`/`.co` bonus (2 pts). Missing `.com` when required is a hard gate unless user overrides. |
| **4. Hong Kong Registry Screening Cleanliness** | **15** | 0 records found for English root, full English name, 2-character Traditional Chinese core, and variant characters (`恆/恒`, `鑑/鑒`, `匯/滙`) = 15; partial 2-char overlap = 5; conflict = 0 (eliminate). |
| **5. Bilingual Phonetics & Cultural Fit** | **10** | Crisp Cantonese 9-tone flow + natural Mandarin + zero awkward homophones + 繁簡同形 bonus = 10. |
| **6. Spelling Precision & Length** | **10** | <= 10 letters, 2–3 syllables, hyphen-free, passes 1-hear spelling test (plus US/UK spelling parity checked) = 10. |
