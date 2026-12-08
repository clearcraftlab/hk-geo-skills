#!/usr/bin/env python3
"""
ClearCraft HK GEO Naming Framework — 6-Dimension GEO Visibility Scorer (0-100)

Combines automated verification output (`verify_brand.py` JSON) with manual/web
screening assessments (HK Companies Registry screening, AI-corpus collision check,
semantic anchoring, and Cantonese/Mandarin phonetic review) to rank candidates.

Note: Never display Namevet's .de-centric heuristic score in client reports.
This scorer reflects Hong Kong & global GEO / AI visibility priorities.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

BANNED_SLOP_TOKENS = {
    "nova", "lumen", "luma", "zenith", "apex", "nexus", "vertex", "quantum",
    "fusion", "synergy", "pulse", "flux", "aura", "orbit", "echo", "atlas",
    "sage", "prism", "spark", "bloom", "forge", "beacon", "catalyst", "elevate", "vivid",
}


def score_domain_matrix(domains: list[dict[str, Any]], required_tlds: set[str]) -> tuple[int, list[str]]:
    notes: list[str] = []
    by_tld = {d["tld"]: d["status"] for d in domains}
    pts = 0

    if by_tld.get("com") == "available":
        pts += 8
    else:
        notes.append(".com unavailable")

    hk_ok = by_tld.get("hk") == "available"
    comhk_ok = by_tld.get("com.hk") == "available"
    if hk_ok and comhk_ok:
        pts += 6
    elif hk_ok or comhk_ok:
        pts += 3
        notes.append("only one of .hk / .com.hk appears available (heuristic DNS)")
    else:
        notes.append("both .hk and .com.hk appear taken")

    if by_tld.get("ai") == "available":
        pts += 4
    else:
        notes.append(".ai unavailable")

    bonus_tlds = [t for t in ("io", "co", "app", "dev") if t in by_tld]
    if bonus_tlds:
        avail_bonus = sum(1 for t in bonus_tlds if by_tld.get(t) == "available")
        pts += round(2 * (avail_bonus / len(bonus_tlds)))

    for req in required_tlds:
        if by_tld.get(req) != "available":
            notes.append(f"HARD GATE FAILED: required TLD .{req} is not available")

    return min(20, pts), notes


def score_spelling_and_length(name: str, variants: list[dict[str, Any]]) -> tuple[int, list[str]]:
    notes: list[str] = []
    clean = re.sub(r"[^a-zA-Z0-9]", "", name)
    pts = 10
    if "-" in name:
        pts -= 3
        notes.append("contains hyphen")
    if len(clean) > 12:
        pts -= 2
        notes.append(f"length {len(clean)} > 12 chars")
    elif len(clean) > 10:
        pts -= 1

    taken_variants = [v["domain"] for v in variants if v.get("status") == "taken"]
    # Check UK/US spelling sibling collision specifically
    for tv in taken_variants:
        if "harbor" in tv or "harbour" in tv:
            pts -= 4
            notes.append(f"UK/US spelling sibling taken: {tv}")
        else:
            notes.append(f"close variant taken: {tv}")

    return max(0, pts), notes


def score_entity_uniqueness(
    verify_item: dict[str, Any],
    screening: dict[str, Any],
) -> tuple[int, list[str]]:
    notes: list[str] = []
    pts = 25

    # App Store & Play Store checks
    for country, sdata in (verify_item.get("stores") or {}).items():
        for platform in ("ios", "android"):
            verdict = sdata.get(platform)
            if verdict == "exact":
                pts -= 12
                notes.append(f"{country.upper()} {platform} exact app match")
            elif verdict == "similar":
                pts -= 4
                notes.append(f"{country.upper()} {platform} similar app listing")

    # GitHub checks
    gh = verify_item.get("github") or {}
    if gh.get("handle_status") == "taken":
        pts -= 4
        notes.append(f"GitHub @{verify_item.get('slug')} handle taken")
    exact_repos = gh.get("exact_repo_count")
    if isinstance(exact_repos, int) and exact_repos > 0:
        pts -= 4
        notes.append(f"{exact_repos} exact-name GitHub repo(s) exist")

    # AI-corpus / web collision assessment from screening input
    corpus_collision = screening.get("ai_corpus_collision", "none")
    if corpus_collision == "same_industry":
        pts = 0
        notes.append("ELIMINATE: same-industry entity collision found in web/AI corpus")
    elif corpus_collision == "adjacent_noise":
        pts = max(0, pts - 10)
        notes.append("adjacent industry or corpus noise found (requires strong disambiguation)")
    elif corpus_collision == "cross_industry":
        pts = max(0, pts - 5)
        notes.append("minor cross-industry name mention found")

    return max(0, pts), notes


def score_candidate(
    verify_item: dict[str, Any],
    screening: dict[str, Any],
    required_tlds: set[str],
) -> dict[str, Any]:
    name = verify_item["name"]
    low = name.lower()
    all_notes: list[str] = []

    # 1. Entity Uniqueness (25)
    uniq_pts, n1 = score_entity_uniqueness(verify_item, screening)
    all_notes.extend(n1)

    # 2. Semantic Anchoring (20)
    sem_pts = int(screening.get("semantic_anchoring_score", 16))
    for slop in BANNED_SLOP_TOKENS:
        if slop in low:
            sem_pts = max(0, sem_pts - 8)
            all_notes.append(f"contains banned stock word '{slop}'")
    sem_pts = max(0, min(20, sem_pts))

    # 3. Domain Matrix (20)
    dom_pts, n3 = score_domain_matrix(verify_item.get("domains", []), required_tlds)
    all_notes.extend(n3)

    # 4. Hong Kong Registry Screening (15)
    hk_status = screening.get("hk_registry_screening", "clear")
    if hk_status == "clear":
        hk_pts = 15
    elif hk_status == "partial_2char":
        hk_pts = 5
        all_notes.append("partial 2-char Chinese prefix overlap in HK public mirrors")
    else:
        hk_pts = 0
        all_notes.append("ELIMINATE: conflict in HK company/trademark screening")

    # 5. Bilingual Phonetics & Cultural Fit (10)
    phon_pts = max(0, min(10, int(screening.get("bilingual_phonetics_score", 8))))

    # 6. Spelling & Length (10)
    spell_pts, n6 = score_spelling_and_length(name, verify_item.get("variants", []))
    all_notes.extend(n6)

    total = uniq_pts + sem_pts + dom_pts + hk_pts + phon_pts + spell_pts
    disqualified = any("ELIMINATE" in n or "HARD GATE FAILED" in n for n in all_notes)
    verdict = "disqualified" if disqualified else ("shortlist" if total >= 80 else "review" if total >= 65 else "drop")

    return {
        "name": name,
        "en_legal": screening.get("en_legal", f"{name} Limited"),
        "tc_legal": screening.get("tc_legal", ""),
        "total_score": total,
        "verdict": verdict,
        "breakdown": {
            "entity_uniqueness_25": uniq_pts,
            "semantic_anchoring_20": sem_pts,
            "domain_matrix_20": dom_pts,
            "hk_registry_screening_15": hk_pts,
            "bilingual_phonetics_10": phon_pts,
            "spelling_length_10": spell_pts,
        },
        "notes": all_notes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score candidates using ClearCraft 6-dimension HK GEO rubric.")
    parser.add_argument("--verify", type=Path, required=True, help="JSON output from verify_brand.py")
    parser.add_argument("--screening", type=Path, help="Optional JSON mapping candidate name -> screening fields")
    parser.add_argument("--require-tlds", nargs="*", default=["com", "hk", "com.hk"], help="Required available TLDs")
    parser.add_argument("--out", type=Path, help="Optional JSON output file")
    args = parser.parse_args()

    verify_data = json.loads(args.verify.read_text(encoding="utf-8"))
    screening_map: dict[str, dict[str, Any]] = {}
    if args.screening and args.screening.exists():
        raw = json.loads(args.screening.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            screening_map = {k.lower(): v for k, v in raw.items()}

    req_tlds = set(args.require_tlds)
    scored = [
        score_candidate(item, screening_map.get(item["name"].lower(), {}), req_tlds)
        for item in verify_data.get("candidates", [])
    ]
    scored.sort(key=lambda x: (x["verdict"] != "disqualified", x["total_score"]), reverse=True)

    output = {
        "framework": "ClearCraft HK GEO Naming Framework (6-Dimension Rubric)",
        "verified_at": verify_data.get("verified_at"),
        "ranking": scored,
    }
    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Scored {len(scored)} candidate(s) -> {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
