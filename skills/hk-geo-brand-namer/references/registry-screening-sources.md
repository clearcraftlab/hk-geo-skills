# Hong Kong, Mainland China & International Registry Screening Sources

> [!IMPORTANT]
> **Screening vs. Official Clearance Rule**: Public business directory mirrors and web search engines are **pre-filing screening tools only**. They typically lag live filings by several days to weeks. **"Not found in public records" NEVER proves a name is unregistered.** Always direct the user to run the free 10-second official search on the day of Form NNC1 submission.

## 1. Automated Web Screening Sources (Allowed in Stage 3)
When screening candidate English roots, full English names, 2-character Traditional Chinese brand cores (`字號`), variant characters, and industry descriptors via web search, target indexed HK corporate & trademark mirrors:
* `cr.gov.hk` & `ipd.gov.hk` (official gazettes and public announcements)
* `webb-site.com`
* `ltddir.com`
* `totalcredit.hk`
* `compadb.com`
* `coltd.hk`
* `hongkongdir.hk`
* `hkgbusiness.com`
* `tempb.com`
* `opencorporates.com`

**Mandatory 3-Level Screening Query Pattern per Candidate:**
1. Exact English brand root + full English name (`"AuthoCite"` / `"AuthoCite GEO and SEO"`).
2. Exact 2-character Traditional Chinese brand core (`"譽引"`) AND common variants (`"鑑引"` + `"鑒引"`).
3. Full Traditional Chinese name + industry descriptor (`"譽引智策搜索"` / `"智策搜索"`).

## 2. Official Authoritative Manual Checks (User-Executed Only)
**STRICT COMPLIANCE RULE**: Never automate scraping of `e-services.cr.gov.hk`, `esearch.ipd.gov.hk`, or `wcjs.sbj.cnipa.gov.cn`, and never attempt to bypass any CAPTCHA or login gate. Always provide the user with these direct links and instructions:

### A. Hong Kong Companies Registry (ICRIS — Free Instant Check)
* **Portal**: https://www.e-services.cr.gov.hk/
* **Steps**:
  1. Select **Unregistered User** (`無帳戶使用者`) → **Search** → **Company Name Search** (`公司名稱查冊`).
  2. Run **Exact Name Search** (`以全名查冊`) and **Starting With** (`以開首字詞查冊`) for:
     * Full proposed English name (e.g., `AuthoCite GEO and SEO Limited`) AND bare front word (`AuthoCite`).
     * Full proposed Traditional Chinese name (e.g., `譽引智策搜索有限公司`) AND 2-character core (`譽引`).
  3. Screenshot the "No matching record found" confirmation on the morning of filing Form NNC1.

### B. Hong Kong Intellectual Property Department (HKIPD — Free Trademark Search)
* **Portal**: https://esearch.ipd.gov.hk/
* **Official Nice Classification Reference**: https://www.ipd.gov.hk/en/trade-marks/index.html
* **Recommended Classes for Tech, GEO/SEO & Professional Agencies**:
  * **Class 35 (Services)**: Advertising, marketing, SEO/GEO consultancy, business management, online retail/promotion.
  * **Class 42 (Services)**: Scientific & technological services, SaaS, AI software design/development, technical audits.
  * **Class 9 (Goods — if distributing downloadable software / mobile apps)**: Computer software, recorded/downloadable digital tools.
* **Cross-Class Note**: HKIPD examiners routinely perform cross-class searches across Classes 9, 35, and 42 for digital/software businesses; check phonetic equivalents as well as exact spellings.

### C. International Trademark Databases (Pre-filled by `scripts/verify_brand.py`)
* **WIPO Global Brand Database (Madrid System)**: `https://branddb.wipo.int/en/quicksearch?by=brandName&v=<NAME>&rows=30`
* **TMview (EU + 70+ National Offices)**: `https://www.tmdn.org/tmview/#/tmview/results?page=1&pageSize=30&criteria=F&basicSearch=<NAME>`
* **EUIPO eSearch**: `https://euipo.europa.eu/eSearch/#basic/1+1+1+1/50+50+50+50/<NAME>`
* **DPMAregister (Germany)**: `https://register.dpma.de/DPMAregister/marke/einsteiger`

### D. Optional Mainland China Screening (When `--cn` / Cross-Border GBA Is Requested)
* **CNIPA Trademark Online Search (國家知識產權局商標局)**: https://wcjs.sbj.cnipa.gov.cn/
* Run Simplified Chinese web screening on the 2-character brand core + AI/software/agency keywords to spot active Mainland AI platforms or registered brands (e.g., catching Mainland products like *太擎AI* or *智擎GEO* early).
