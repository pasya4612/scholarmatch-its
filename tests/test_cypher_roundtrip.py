"""Uji round-trip skrip Cypher: CSV -> graph -> baris -> facts.pl harus identik
dengan CSV -> facts.pl. Dijalankan pada engine openCypher tertanam (FalkorDB Lite)
agar bisa diuji tanpa server; di produksi, kueri yang sama dijalankan di Neo4j 5.

    pip install falkordblite && python -m tests.test_cypher_roundtrip
"""
import tempfile
from pathlib import Path

from redislite.falkordb_client import FalkorDB

from kb.kbdata import load_csv, build_facts
from kb.neo4j_io import load, export

ROOT = Path(__file__).resolve().parents[1]


def body(facts: str) -> list[str]:
    """Hanya klausa fakta (tanpa komentar, baris kosong, dan direktif)."""
    return [l for l in facts.splitlines() if l and not l.startswith(("%", ":-"))]


def main():
    kb = load_csv(ROOT / "data")
    with tempfile.TemporaryDirectory() as d:
        g = FalkorDB(str(Path(d) / "kb.db")).select_graph("scholarmatch")

        def run(q, p):
            r = g.query(q, p)
            cols = [h[1] for h in (r.header or [])]
            return [dict(zip(cols, row)) for row in r.result_set]
        load(run, kb)
        counts = {lbl: g.query(f"MATCH (n:{lbl}) RETURN count(n)").result_set[0][0]
                  for lbl in ["Scholarship", "Provider", "Requirement", "Atomic", "Disjunctive",
                              "Document", "Source", "Attribute", "Region", "AcademicUnit"]}
        rels = g.query("MATCH ()-[r]->() RETURN type(r), count(r) ORDER BY type(r)").result_set
        kb2 = export(run)
    a, b = body(build_facts(kb, "csv")), body(build_facts(kb2, "graph"))
    print("node:", counts)
    print("relasi:", dict(rels))
    if sorted(a) == sorted(b):                 # urutan klausa fakta tidak memengaruhi semantik
        print(f"ROUND-TRIP OK: {len(a)} klausa fakta identik (urutan klausa tidak berpengaruh)")
    else:
        import difflib
        print("\n".join(list(difflib.unified_diff(sorted(a), sorted(b), lineterm=""))[:40]))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
