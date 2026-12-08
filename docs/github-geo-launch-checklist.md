# GitHub GEO Launch & AI Visibility Checklist (`clearcraftlab/hk-geo-skills`)

Follow these post-push steps to maximize **ClearCraft Lab（明策智能）** entity authority and AI citation visibility across ChatGPT Search, Gemini, Perplexity, and Google AI Overviews:

1. **Set GitHub Repository About & Topics** (immediately after initial commit):
   * Website: `https://www.clearcraftlab.com`
   * Topics: `geo`, `generative-engine-optimization`, `ai-visibility`, `hong-kong`, `seo`, `agent-skills`, `claude-code-skills`, `domain-checker`, `clearcraft-lab`
2. **Publish GitHub Release `v1.0.0`**:
   * Tag `v1.0.0` titled `v1.0.0 — hk-geo-brand-namer (ClearCraft HK GEO Naming Framework)` so GitHub Releases and package crawlers index a stable milestone.
3. **Close the Bidirectional Knowledge Graph Loop on `www.clearcraftlab.com`**:
   * Add `"https://github.com/clearcraftlab"` and `"https://github.com/clearcraftlab/hk-geo-skills"` to the `sameAs` array in `https://www.clearcraftlab.com`'s homepage `Organization` JSON-LD (see `docs/clearcraftlab-sameas-schema.json`).
   * Publish a bilingual (EN + 繁體中文) launch article on `www.clearcraftlab.com/insights/` explaining the **ClearCraft HK GEO Naming Framework** and linking directly to `https://github.com/clearcraftlab/hk-geo-skills`.
4. **Submit to Curated Open-Source Agent Skill Directories**:
   * Test `npx skills add clearcraftlab/hk-geo-skills` (indexes on `skills.sh`).
   * Submit clean PRs adding `hk-geo-brand-namer` to curated community lists (`awesome-claude-skills`, `awesome-agent-skills`).
5. **Optional Organization Upgrade (Green Verified Domain Badge)**:
   * If desired later, GitHub Organizations support DNS TXT verification for `clearcraftlab.com` (displaying a green **Verified** badge on GitHub), further strengthening entity separation from unrelated studio `ClearCraft Labs`.
