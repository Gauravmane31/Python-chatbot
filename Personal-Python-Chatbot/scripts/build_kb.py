"""Assemble the canonical, curated Python knowledge base from modular builders.

Reads the preserved baseline snapshot (reports/baseline/baseline_knowledge_base.json),
upgrades all 182 curated entries (py001-py120, py446-py507), removes the 325 hollow
template scaffolding entries (py121-py445, preserved in the baseline snapshot), and
adds 63 deeply curated entries (py508-py570) across all 16 canonical categories.
"""

from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

from kb_builder.schema import CANONICAL_CATEGORIES, CANONICAL_CATEGORY_NAMES, DIFFICULTIES
from kb_builder.upgrade_existing import load_and_upgrade_existing
from kb_builder.new_core import build_new_core_entries
from kb_builder.new_ecosystem import build_new_ecosystem_entries

ROOT = Path(__file__).resolve().parents[1]
BASELINE_PATH = ROOT / "reports" / "baseline" / "baseline_knowledge_base.json"
OUT_KB_PATH = ROOT / "data" / "knowledge_base.json"
OUT_TAXONOMY_PATH = ROOT / "data" / "taxonomy.json"


def main() -> None:
    if not BASELINE_PATH.exists():
        raise FileNotFoundError(f"Baseline snapshot missing: {BASELINE_PATH}")

    existing = load_and_upgrade_existing(BASELINE_PATH)
    new_core = build_new_core_entries()
    new_eco = build_new_ecosystem_entries()
    all_entries = existing + new_core + new_eco

    # Validate unique IDs
    ids = [e["id"] for e in all_entries]
    if len(ids) != len(set(ids)):
        dups = [k for k, v in Counter(ids).items() if v > 1]
        raise ValueError(f"Duplicate IDs found: {dups}")
    id_set = set(ids)

    # Validate categories, difficulties, and clean dangling references
    for e in all_entries:
        assert e["category"] in CANONICAL_CATEGORY_NAMES, f"{e['id']} invalid category {e['category']}"
        assert e["difficulty"] in DIFFICULTIES, f"{e['id']} invalid difficulty {e['difficulty']}"
        e["prerequisites"] = [pid for pid in e.get("prerequisites", []) if pid in id_set and pid != e["id"]]
        e["related_ids"] = [rid for rid in e.get("related_ids", []) if rid in id_set and rid != e["id"]]

    # Write taxonomy and knowledge base
    OUT_TAXONOMY_PATH.write_text(
        json.dumps({"version": "2.0.0", "categories": CANONICAL_CATEGORIES}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    OUT_KB_PATH.write_text(
        json.dumps(all_entries, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote {len(all_entries)} curated entries to {OUT_KB_PATH}")
    print("By origin:", dict(Counter(e["content_origin"] for e in all_entries)))
    print("By difficulty:", dict(Counter(e["difficulty"] for e in all_entries)))
    print("By category count:", len(Counter(e["category"] for e in all_entries)))
    for cat in CANONICAL_CATEGORIES:
        cnt = sum(1 for e in all_entries if e["category"] == cat["name"])
        print(f"  {cat['order']:2d}. {cat['name']:32s} : {cnt}")


if __name__ == "__main__":
    main()
