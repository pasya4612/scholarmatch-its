"""CSV -> engine/facts.pl (jalur tanpa server; jalur Neo4j ada di kb/neo4j_io.py)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from kb.kbdata import load_csv, validate, build_facts, stats

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--out", default=str(ROOT / "engine" / "facts.pl"))
    ap.add_argument("--periode", type=int, default=2026, help="periode_aktif/1 yang ditulis ke facts.pl")
    a = ap.parse_args()
    kb = load_csv(a.data)
    errs = validate(kb)
    if errs:
        raise SystemExit("Data tidak valid:\n  " + "\n  ".join(errs))
    Path(a.out).write_text(build_facts(kb, origin="data/*.csv", period=a.periode), encoding="utf-8")
    print(json.dumps(stats(kb), indent=2))


if __name__ == "__main__":
    main()
