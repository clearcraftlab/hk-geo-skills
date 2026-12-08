# Third-Party Licenses & Acknowledgements

This repository includes domain/store/GitHub verification patterns, trademark link generators, and anti-slop naming principles adapted from the following MIT-licensed open-source project:

---

## Namevet / Availability-Checker (`MikaStiebitz/Availability-Checker`)
* **Source**: https://github.com/MikaStiebitz/Availability-Checker
* **Components adapted**: Multi-TLD RDAP + DoH lookup pattern, Apple iTunes Search API verification flow, GitHub handle/repo checking concepts, international trademark deep links (WIPO, TMview, EUIPO, DPMA for Nice classes 9, 35, 42), and anti-AI-slop naming criteria from `skills/creative-naming/SKILL.md`.
* **Modifications by ClearCraft Lab**: Rewritten as a standalone zero-dependency Python engine (`scripts/verify_brand.py`), extended with Verisign `domain`-prefixed WHOIS, sequential `.ai` WHOIS with rate-limit retries, HKIRC authoritative DNS checks for `.hk` / `.com.hk`, Hong Kong Companies Registry (Cap. 622) and HKIPD screening guides, Cantonese/Traditional/Simplified Chinese naming frameworks, ClearCraft 6-dimension GEO Visibility scoring, and parameterized Traditional Chinese PDF reporting.

```text
MIT License

Copyright (c) 2026 Mika Stiebitz

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
