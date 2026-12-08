#!/usr/bin/env python3
"""
ClearCraft Lab — Parameterized Traditional Chinese Two-Table PDF Report Renderer

Renders a two-page A4 landscape executive report (Table 1: Domains/Stores/GitHub/GEO Strategy;
Table 2: Hong Kong English & Traditional Chinese Registry Pre-Filing Screening) from JSON data
via Headless Chrome/Chromium. Defaults to ClearCraft Lab branding, fully customizable via CLI flags.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR.parent / "assets"
DEFAULT_TEMPLATE = ASSETS_DIR / "report_template.html"
DEFAULT_LOGO = ASSETS_DIR / "clearcraft-lab-logo.png"


def find_chrome() -> str:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise FileNotFoundError(
        "Headless Chrome/Chromium binary not found. Install Google Chrome or Chromium, "
        "or pass --chrome-bin /path/to/chrome."
    )


def esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def build_logo_html(logo_path: Path | None, brand_name: str) -> str:
    if logo_path and logo_path.exists():
        b64 = base64.b64encode(logo_path.read_bytes()).decode("ascii")
        mime = "image/svg+xml" if logo_path.suffix.lower() == ".svg" else "image/png"
        return f'<img class="brand-logo" src="data:{mime};base64,{b64}" alt="{esc(brand_name)}" />'
    return f'<div class="brand-text-fallback">{esc(brand_name)}</div>'


def render_table1_rows(items: list[dict[str, Any]]) -> str:
    rows: list[str] = []
    for idx, item in enumerate(items, start=1):
        num = esc(item.get("index") or f"{idx:02d}")
        en_brand = esc(item.get("en_brand", ""))
        en_legal = esc(item.get("en_legal", ""))
        tc_legal = esc(item.get("tc_legal", ""))
        tc_note = esc(item.get("tc_note", ""))
        domain_line = item.get("domain_summary_html") or esc(item.get("domain_summary", ""))
        store_line = item.get("store_github_summary_html") or esc(item.get("store_github_summary", ""))
        strategy_title = esc(item.get("strategy_title", ""))
        strategy_reason = item.get("strategy_reason_html") or esc(item.get("strategy_reason", ""))

        rows.append(f"""
      <tr>
        <td class="num-cell">{num}</td>
        <td>
          <span class="en-name">{en_brand}</span>
          <span class="en-sub">{en_legal}</span>
        </td>
        <td>
          <span class="tc-name">{tc_legal}</span>
          <span class="tc-note">{tc_note}</span>
        </td>
        <td>{domain_line}<br>{store_line}</td>
        <td><span class="strategy-title">{strategy_title}</span>{strategy_reason}</td>
      </tr>""")
    return "\n".join(rows)


def render_table2_rows(items: list[dict[str, Any]]) -> str:
    rows: list[str] = []
    for idx, item in enumerate(items, start=1):
        num = esc(item.get("index") or f"{idx:02d}")
        en_legal = esc(item.get("en_legal", ""))
        hk_en = item.get("hk_en_screening_html") or esc(item.get("hk_en_screening", "公開未見紀錄"))
        tc_legal = esc(item.get("tc_legal", ""))
        tc_alt = esc(item.get("tc_alt_note", ""))
        hk_tc = item.get("hk_tc_screening_html") or esc(item.get("hk_tc_screening", "公開未見紀錄"))
        badge = esc(item.get("hk_assessment_badge", "公開未見重複"))
        note = esc(item.get("hk_assessment_note", "須於遞交 NNC1 當日以官方 ICRIS 即時查冊確認"))
        alt_html = f'<span class="tc-note">{tc_alt}</span>' if tc_alt else ""

        rows.append(f"""
      <tr>
        <td class="num-cell">{num}</td>
        <td><span class="en-name">{en_legal}</span></td>
        <td>{hk_en}</td>
        <td><span class="tc-name">{tc_legal}</span>{alt_html}</td>
        <td>{hk_tc}</td>
        <td><span class="ok-tag">{badge}</span><span class="tc-note">{note}</span></td>
      </tr>""")
    return "\n".join(rows)


def render_notes(notes: list[str]) -> str:
    default_notes = [
        "<strong>證據等級說明：</strong>本報告中 <code>.com / .ai / .io / .co / .net / .org / .app / .dev</code> 屬官方 WHOIS/RDAP 權威查詢；<code>.hk / .com.hk</code> 屬 HKIRC 權威 DNS 啟發式推斷；香港公司名錄與商標庫檢索屬公開資料前置篩查（未見紀錄不等於官方最終核准）。",
        "<strong>香港中文法定名稱規則：</strong>香港《公司名稱註冊指引》規定中文法定名稱不得夾雜英文字母，須以純繁體中文及「有限公司」結尾；並已同步排查常見異體字（如 恆/恒、匯/滙、鑑/鑒）。",
        "<strong>遞交 NNC1 當日標準動作：</strong>正式遞交法團成立表格（NNC1）當日，請由申請人或公司秘書於香港公司註冊處電子服務網站（<code>https://www.e-services.cr.gov.hk/</code>）及知識產權署網上商標檢索系統（<code>https://esearch.ipd.gov.hk/</code>，建議核對 Nice 第 9、35 及 42 類）完成免費即時查冊，並即日鎖定核心網域。",
    ]
    lines = notes if notes else default_notes
    return "\n".join(f"      <li>{line}</li>" for line in lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render ClearCraft Lab Traditional Chinese GEO naming PDF report.")
    parser.add_argument("--input", type=Path, required=True, help="Input report_data.json path.")
    parser.add_argument("--output", type=Path, required=True, help="Output PDF file path.")
    parser.add_argument("--brand-name", default=None, help="Brand header name (default: ClearCraft Lab).")
    parser.add_argument("--logo", type=Path, default=None, help="Path to PNG/SVG logo (pass 'none' to disable).")
    parser.add_argument("--accent", default="#0f766e", help="Hex accent color (default: #0f766e).")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="HTML template path.")
    parser.add_argument("--chrome-bin", default=None, help="Optional Chrome/Chromium executable path.")
    parser.add_argument("--keep-html", type=Path, default=None, help="Optional path to save rendered HTML.")
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    brand_name = args.brand_name or data.get("brand_name") or "ClearCraft Lab"

    logo_path: Path | None
    if str(args.logo) == "none":
        logo_path = None
    elif args.logo is not None:
        logo_path = args.logo
    else:
        logo_path = DEFAULT_LOGO if DEFAULT_LOGO.exists() else None

    tpl = args.template.read_text(encoding="utf-8")
    verified_date = data.get("verified_date") or dt.date.today().strftime("%Y 年 %m 月 %d 日")

    replacements = {
        "{{BRAND_NAME}}": esc(brand_name),
        "{{ACCENT_COLOR}}": esc(args.accent),
        "{{LOGO_HTML}}": build_logo_html(logo_path, brand_name),
        "{{REPORT_TITLE}}": esc(data.get("report_title", "香港新公司 GEO 命名與零撞名核對報告")),
        "{{REPORT_SUBTITLE}}": esc(data.get("report_subtitle", "全球與香港網域、雙區應用商店、GitHub 及香港公司名錄前置篩查方案")),
        "{{VERIFIED_DATE}}": esc(verified_date),
        "{{JURISDICTION}}": esc(data.get("jurisdiction", "香港特別行政區及國際市場")),
        "{{TABLE1_TITLE}}": esc(data.get("table1_title", "候選公司名稱、全球與香港網域狀態及命名策略總表")),
        "{{TABLE1_SUBTITLE}}": esc(data.get("table1_subtitle", "已核驗多後綴網域（標明權威 WHOIS/RDAP 與啟發式 DNS）、港美雙區應用商店及 GitHub")),
        "{{TABLE1_ROWS}}": render_table1_rows(data.get("candidates", [])),
        "{{PAGE2_TITLE}}": esc(data.get("page2_title", "香港公司註冊名錄與商標庫中英文前置篩查表")),
        "{{PAGE2_SUBTITLE}}": esc(data.get("page2_subtitle", "涵蓋香港公司註冊處公開紀錄、知識產權署公開紀錄及各大香港商業登記資料庫（含異體字比對）")),
        "{{TABLE2_TITLE}}": esc(data.get("table2_title", "香港英文及繁體中文公司名稱逐項公開篩查結果")),
        "{{TABLE2_SUBTITLE}}": esc(data.get("table2_subtitle", "同時檢索「完整法定全稱」、「英文主詞根」及「繁體中文兩字核心字號」")),
        "{{TABLE2_ROWS}}": render_table2_rows(data.get("candidates", [])),
        "{{NOTES_ITEMS}}": render_notes(data.get("notes", [])),
        "{{FOOTER_TEXT}}": esc(data.get("footer_text", "香港新公司 GEO 命名與網域查重報告（繁體中文版）")),
    }
    html_out = tpl
    for k, v in replacements.items():
        html_out = html_out.replace(k, v)

    html_path = args.keep_html or args.output.with_suffix(".html")
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html_out, encoding="utf-8")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    chrome_bin = args.chrome_bin or find_chrome()
    subprocess.run(
        [
            chrome_bin,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={args.output.resolve()}",
            f"file://{html_path.resolve()}",
        ],
        check=True,
    )
    if not args.keep_html:
        html_path.unlink(missing_ok=True)
    print(f"Generated PDF: {args.output} ({args.output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
