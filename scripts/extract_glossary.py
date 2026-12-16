"""Extract aligned English -> Simplified Chinese glossary from a local Stellaris installation.

Because official Stellaris localisation text is proprietary to Paradox Interactive,
this repository does NOT redistribute the full 34k+ term dictionary. Licensed game
owners can run this script locally to generate `stellaris_core_glossary.json` and
`stellaris_core_glossary.csv` for use with `locguard --glossary`.

Usage:
    python scripts/extract_glossary.py --game-dir "C:/Program Files (x86)/Steam/steamapps/common/Stellaris" --out-dir data
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

LINE_RE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):(?:\d+)?\s+"((?:\\.|[^"\\])*)"\s*(?:#.*)?$')
COLOR_RE = re.compile(r"§[A-Za-z0-9!]")
VAR_OR_SCRIPT_RE = re.compile(r"(\$[A-Za-z0-9_.\-|+=%@:]+\$|\[[^\]]+\]|£[A-Za-z0-9_]+£|\\n)")

CATEGORY_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("Ethics & Civics", ("ethic_", "civic_", "auth_", "gov_", "origin_")),
    (
        "Diplomacy & Federations",
        (
            "diplo_",
            "federation_",
            "resolution_",
            "opinion_",
            "casus_belli_",
            "war_goal_",
            "espionage_",
            "spy_",
        ),
    ),
    ("Policies & Edicts", ("policy_", "edict_", "decision_", "faction_")),
    ("Traditions & Ascension", ("tradition_", "ap_", "tr_")),
    ("Tech & Buildings", ("tech_", "building_", "district_", "starbase_")),
    ("Jobs & Resources", ("job_", "mod_", "resource_")),
    ("Traits & Species", ("trait_", "species_")),
]


def parse_yml(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    with path.open("r", encoding="utf-8-sig", errors="replace") as f:
        for raw_line in f:
            m = LINE_RE.match(raw_line)
            if m:
                entries[m.group(1)] = m.group(2)
    return entries


def classify_key(key: str) -> str:
    low = key.lower()
    for cat, prefixes in CATEGORY_RULES:
        if low.startswith(prefixes):
            return cat
    return "Other"


def is_clean_short_term(en: str, zh: str) -> bool:
    if not en or not zh or en == zh:
        return False
    if len(en) > 55 or len(en.split()) > 6:
        return False
    if VAR_OR_SCRIPT_RE.search(en) or VAR_OR_SCRIPT_RE.search(zh):
        return False
    if en.endswith("_desc") or "_desc_" in en:
        return False
    return True


def extract_glossary(game_dir: Path, out_dir: Path) -> int:
    loc_dir = game_dir / "localisation"
    en_dir = loc_dir / "english"
    zh_dir = loc_dir / "simp_chinese"
    if not en_dir.is_dir() or not zh_dir.is_dir():
        raise FileNotFoundError(
            f"Expected 'localisation/english' and 'localisation/simp_chinese' under {game_dir}"
        )

    out_dir.mkdir(parents=True, exist_ok=True)
    glossary_map: dict[str, dict[str, str]] = {}

    for en_file in sorted(en_dir.glob("*_l_english.yml")):
        zh_file = zh_dir / en_file.name.replace("_l_english.yml", "_l_simp_chinese.yml")
        if not zh_file.exists():
            continue
        en_dict = parse_yml(en_file)
        zh_dict = parse_yml(zh_file)

        for key, en_raw in en_dict.items():
            if key not in zh_dict or key.lower().endswith("_desc"):
                continue
            en_clean = COLOR_RE.sub("", en_raw).strip()
            zh_clean = COLOR_RE.sub("", zh_dict[key]).strip()
            if not is_clean_short_term(en_clean, zh_clean):
                continue

            norm = en_clean.lower()
            cat = classify_key(key)
            if norm not in glossary_map or (glossary_map[norm]["category"] == "Other" and cat != "Other"):
                glossary_map[norm] = {
                    "en": en_clean,
                    "zh": zh_clean,
                    "category": cat,
                    "key": key,
                    "source_file": en_file.name,
                }

    rows = sorted(glossary_map.values(), key=lambda r: (r["category"], r["en"].lower()))
    cat_counts = Counter(r["category"] for r in rows)

    csv_path = out_dir / "stellaris_core_glossary.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["category", "en", "zh", "key", "source_file"])
        writer.writeheader()
        writer.writerows(rows)

    json_path = out_dir / "stellaris_core_glossary.json"
    json_path.write_text(
        json.dumps({r["en"]: r["zh"] for r in rows}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Extracted {len(rows)} aligned EN -> ZH terms to {out_dir}")
    for cat, cnt in cat_counts.most_common():
        print(f"  {cat}: {cnt}")
    return len(rows)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract official EN -> Simplified Chinese glossary from a local Stellaris install."
    )
    parser.add_argument("--game-dir", required=True, help="Path to local Stellaris installation folder.")
    parser.add_argument("--out-dir", default="data", help="Output directory (default: data).")
    args = parser.parse_args()
    extract_glossary(Path(args.game_dir), Path(args.out_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
