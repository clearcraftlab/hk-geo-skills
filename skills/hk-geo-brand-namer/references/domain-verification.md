# Domain Verification Methods & Known Pitfalls

Every domain availability result reported by `hk-geo-brand-namer` MUST disclose both its **method** and its **confidence tier** (`authoritative` vs `heuristic`), along with the **verification date**.

## 1. Per-TLD Method & Confidence Matrix

| TLD | Primary Method | Confidence Tier | Important Operational Notes |
| :--- | :--- | :--- | :--- |
| `.com`, `.net` | Verisign WHOIS (`whois.verisign-grs.com`) | **Authoritative** | Always prefix queries with `domain <example.com>` to prevent partial-match noise against nameserver or registrar records. |
| `.ai` | NIC.AI WHOIS (`whois.nic.ai`) | **Authoritative** | **Must run sequentially** with `>= 0.35s` spacing and retry logic. Parallel bursts trigger silent rate-limit drops that look like false `"taken"` results. |
| `.io` | NIC.IO WHOIS (`whois.nic.io`) | **Authoritative** | Direct port-43 WHOIS returns `Domain not found.` when free (more reliable than DNS-only fallbacks). |
| `.co` | Registry.co WHOIS (`whois.registry.co`) | **Authoritative** | Direct port-43 WHOIS returns `DOMAIN NOT FOUND` when free. |
| `.org` | PIR WHOIS (`whois.pir.org`) | **Authoritative** | Returns `Domain not found.` when free. |
| `.cn` | CNNIC WHOIS (`whois.cnnic.cn`) | **Authoritative** | Returns `No matching record.` when free. Useful for optional Greater Bay Area / Mainland brand protection. |
| `.app`, `.dev`, `.de` | Official RDAP (`rdap.org` / `rdap.denic.de`) | **Authoritative** | Verify `rdap.org` actually redirected to a registry RDAP server; an unredirected `rdap.org` HTTP 404 only means no RDAP bootstrap entry exists. |
| `.hk`, `.com.hk` | HKIRC Authoritative DNS (`dig @c.hkirc.net.hk <domain> NS`) or DoH fallback | **Heuristic** | **`whois.hkirc.hk` port-43 queries frequently return empty output.** Querying HKIRC's authoritative TLD nameserver for `NXDOMAIN` is the reliable automated check, **but** a domain that is registered yet holds no delegated NS records can also return `NXDOMAIN`. Always double-check final `.hk` / `.com.hk` picks at an HKIRC-accredited registrar before committing. |
| `.eu` | Cloudflare DoH DNS (`NS` lookup) | **Heuristic** | `Status: 3` (`NXDOMAIN`) indicates likely available; `Status: 0` (even without NS answers) is treated conservatively as `taken`. |

## 2. Mandatory Variant & Spelling Protection Checks
* **British / Hong Kong vs. American Spelling**: Whenever a Hong Kong candidate uses British spelling (`Harbour`, `Centre`, `Optimise`, `Fibre`), ALWAYS check the American spelling (`Harbor`, `Center`, `Optimize`, `Fiber`) on `.com` and web search. A collision on the US spelling (`HarborRank` vs `HarbourRank`) will still cause international brand confusion and AI entity conflation.
* **Plural & Prefix Defenses**: Check `<name>s.com` and `get<name>.com` so you spot active neighboring brands early.

## 3. GitHub Rate-Limit Resilience
* Unauthenticated GitHub repository search (`api.github.com/search/repositories`) hits a 10 requests/minute ceiling after ~3–5 batch calls.
* `scripts/verify_brand.py` always checks `@handle` availability via lightweight `HEAD https://github.com/<slug>` (404 = free, zero API quota cost) and degrades gracefully if unauthenticated repo search is rate-limited (set `GITHUB_TOKEN` for batches > 5 names, or supplement with `site:github.com "<name>"` web search).
