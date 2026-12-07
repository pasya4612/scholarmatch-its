"""Muat KB dari CSV ke Neo4j, dan baca kembali KB dari Neo4j.

Pemakaian:
    python -m kb.neo4j_io load   --uri bolt://localhost:7687 --user neo4j --password <pw>
    python -m kb.neo4j_io export --uri ... (menulis engine/facts.pl dari graph)

Semua kueri hanya memakai openCypher standar + skema Neo4j 5 (tanpa APOC),
sehingga fungsi run(query, params) dapat diganti untuk pengujian.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from kb.kbdata import load_csv, validate, build_facts

ROOT = Path(__file__).resolve().parents[1]

REGION_LEVELS = {"negara", "provinsi", "kota", "kabupaten"}

# ------------------------------------------------------------- loading ---
LOAD = {
    "providers": """
UNWIND $rows AS row
MERGE (p:Provider {id: row.id})
SET p.name = row.nama, p.type = row.jenis""",
    "scholarships": """
UNWIND $rows AS row
MERGE (s:Scholarship {id: row.id})
SET s.name = row.nama, s.fundingSource = row.sumber_dana,
    s.bondedService = (row.ikatan_dinas = 'true'), s.period = toInteger(row.periode)
WITH s, row
MATCH (p:Provider {id: row.penyedia})
MERGE (s)-[:PROVIDED_BY]->(p)""",
    "sources": """
UNWIND $rows AS row
MERGE (x:Source {id: row.id})
SET x.title = row.judul, x.publisher = row.penerbit, x.url = row.url,
    x.accessed = row.diakses, x.type = row.jenis""",
    "attributes": """
UNWIND $rows AS row
MERGE (a:Attribute {id: row.id})
SET a.label = row.label, a.type = row.tipe, a.category = row.kategori, a.question = row.pertanyaan""",
    "regions": """
UNWIND $rows AS row
MERGE (r:Region {id: row.id}) SET r.label = row.label, r.level = row.jenis""",
    "units": """
UNWIND $rows AS row
MERGE (u:AcademicUnit {id: row.id}) SET u.label = row.label, u.level = row.jenis""",
    "region_part_of": """
UNWIND $rows AS row
MATCH (c:Region {id: row.id}), (p:Region {id: row.induk})
MERGE (c)-[:PART_OF]->(p)""",
    "unit_part_of": """
UNWIND $rows AS row
MATCH (c:AcademicUnit {id: row.id}), (p:AcademicUnit {id: row.induk})
MERGE (c)-[:PART_OF]->(p)""",
    "scales": """
UNWIND $rows AS row
MERGE (v:ScaleValue {scale: row.skala, value: row.nilai})
SET v.rank = toInteger(row.peringkat)""",
    # syarat atomik yang berdiri sendiri (termasuk syarat dokumen)
    "req_standalone": """
UNWIND $rows AS row
MERGE (r:Requirement {id: row.id})
SET r.attribute = row.atribut, r.operator = row.operator, r.value = row.nilai, r.param = row.param,
    r.kind = row.jenis, r.category = row.kategori, r.period = toInteger(row.periode), r.text = row.teks
WITH r, row
MATCH (s:Scholarship {id: row.beasiswa})
MERGE (s)-[:HAS_REQUIREMENT]->(r)""",
    # syarat atomik di dalam grup disjungtif: Scholarship -> Disjunctive -> Atomic
    "req_grouped": """
UNWIND $rows AS row
MERGE (g:Requirement:Disjunctive {id: row.grup})
SET g.kind = row.jenis, g.period = toInteger(row.periode)
MERGE (r:Requirement {id: row.id})
SET r.attribute = row.atribut, r.operator = row.operator, r.value = row.nilai, r.param = row.param,
    r.kind = row.jenis, r.category = row.kategori, r.period = toInteger(row.periode), r.text = row.teks
MERGE (g)-[a:ALTERNATIVE {branch: row.cabang}]->(r)
WITH g, row
MATCH (s:Scholarship {id: row.beasiswa})
MERGE (s)-[:HAS_REQUIREMENT]->(g)""",
    "req_labels": """
MATCH (r:Requirement) WHERE r.kind = 'dokumen' SET r:Document""",
    "req_atomic_label": """
MATCH (r:Requirement) WHERE r.kind <> 'dokumen' AND NOT r:Disjunctive SET r:Atomic""",
    "req_sources": """
UNWIND $rows AS row
MATCH (r:Requirement {id: row.id}), (x:Source {id: row.sumber})
MERGE (r)-[e:SOURCED_FROM]->(x) SET e.locator = row.lokasi""",
    "req_attribute": """
UNWIND $rows AS row
MATCH (r:Requirement {id: row.id}), (a:Attribute {id: row.atribut})
MERGE (r)-[:ON_ATTRIBUTE]->(a)""",
    "req_refers_place": """
UNWIND $rows AS row
UNWIND split(row.nilai, '|') AS v
MATCH (r:Requirement {id: row.id}), (x:Region {id: v})
MERGE (r)-[:REFERS_TO]->(x)""",
    "req_refers_unit": """
UNWIND $rows AS row
UNWIND split(row.nilai, '|') AS v
MATCH (r:Requirement {id: row.id}), (x:AcademicUnit {id: v})
MERGE (r)-[:REFERS_TO]->(x)""",
    "req_refers_scholarship": """
UNWIND $rows AS row
MATCH (r:Requirement {id: row.id}), (x:Scholarship {id: row.nilai})
MERGE (r)-[:REFERS_TO]->(x)""",
    "exclusivity": """
UNWIND $rows AS row
MATCH (a:Scholarship {id: row.beasiswa_a}), (b:Scholarship {id: row.beasiswa_b}), (x:Source {id: row.sumber})
MERGE (a)-[e:EXCLUSIVE_WITH]->(b)
SET e.reason = row.alasan, e.source = x.id, e.locator = row.lokasi""",
}


def load(run, kb: dict) -> None:
    """run(query, params) -> list of rows. Urutan penting: node dulu, lalu relasi."""
    h = kb["hierarchy"]
    regions = [r for r in h if r["jenis"] in REGION_LEVELS]
    units = [r for r in h if r["jenis"] not in REGION_LEVELS]
    reqs = kb["requirements"]
    run(LOAD["providers"], {"rows": kb["providers"]})
    run(LOAD["scholarships"], {"rows": kb["scholarships"]})
    run(LOAD["sources"], {"rows": kb["sources"]})
    run(LOAD["attributes"], {"rows": kb["attributes"]})
    run(LOAD["regions"], {"rows": regions})
    run(LOAD["units"], {"rows": units})
    run(LOAD["region_part_of"], {"rows": [r for r in regions if r["induk"]]})
    run(LOAD["unit_part_of"], {"rows": [r for r in units if r["induk"]]})
    run(LOAD["scales"], {"rows": kb["scales"]})
    run(LOAD["req_standalone"], {"rows": [r for r in reqs if not r["grup"]]})
    run(LOAD["req_grouped"], {"rows": [r for r in reqs if r["grup"]]})
    run(LOAD["req_labels"], {})
    run(LOAD["req_atomic_label"], {})
    src_rows = [{"id": r["id"], "sumber": s, "lokasi": r["lokasi"]}
                for r in reqs for s in r["sumber"].split("|")]
    run(LOAD["req_sources"], {"rows": src_rows})
    run(LOAD["req_attribute"], {"rows": [r for r in reqs if r["jenis"] != "dokumen"]})
    dalam = [r for r in reqs if r["operator"] in ("dalam", "tidak_dalam")]
    run(LOAD["req_refers_place"], {"rows": dalam})
    run(LOAD["req_refers_unit"], {"rows": dalam})
    run(LOAD["req_refers_scholarship"], {"rows": [r for r in reqs if r["operator"] == "memuat"]})
    run(LOAD["exclusivity"], {"rows": kb["exclusivity"]})


# ----------------------------------------------------------- exporting ---
EXPORT = {
    "providers": "MATCH (p:Provider) RETURN p.id AS id, p.name AS nama, p.type AS jenis ORDER BY id",
    "scholarships": """
MATCH (s:Scholarship)-[:PROVIDED_BY]->(p:Provider)
RETURN s.id AS id, s.name AS nama, p.id AS penyedia, s.fundingSource AS sumber_dana,
       CASE WHEN s.bondedService THEN 'true' ELSE 'false' END AS ikatan_dinas,
       toString(s.period) AS periode ORDER BY id""",
    "sources": """
MATCH (x:Source) RETURN x.id AS id, x.title AS judul, x.publisher AS penerbit, x.url AS url,
       x.accessed AS diakses, x.type AS jenis ORDER BY id""",
    "attributes": """
MATCH (a:Attribute) RETURN a.id AS id, a.label AS label, a.type AS tipe, a.category AS kategori,
       a.question AS pertanyaan ORDER BY id""",
    "hierarchy": """
MATCH (n) WHERE n:Region OR n:AcademicUnit
OPTIONAL MATCH (n)-[:PART_OF]->(p)
RETURN n.id AS id, n.label AS label, n.level AS jenis, coalesce(p.id, '') AS induk ORDER BY id""",
    "scales": """
MATCH (v:ScaleValue) RETURN v.scale AS skala, v.value AS nilai, toString(v.rank) AS peringkat
ORDER BY skala, v.rank""",
    "requirements": """
MATCH (s:Scholarship)-[:HAS_REQUIREMENT]->(top:Requirement)
OPTIONAL MATCH (top)-[alt:ALTERNATIVE]->(child:Requirement)
WITH s, top, alt, coalesce(child, top) AS r
MATCH (r)-[e:SOURCED_FROM]->(x:Source)
WITH s, top, alt, r, e, x ORDER BY x.id
WITH s, top, alt, r, collect(x.id) AS sumber, collect(e.locator) AS lokasi
RETURN r.id AS id, s.id AS beasiswa,
       CASE WHEN alt IS NULL THEN '' ELSE top.id END AS grup,
       CASE WHEN alt IS NULL THEN '' ELSE alt.branch END AS cabang,
       r.attribute AS atribut, r.operator AS operator, r.value AS nilai, r.param AS param,
       r.kind AS jenis, r.category AS kategori, toString(r.period) AS periode, r.text AS teks,
       sumber, head(lokasi) AS lokasi
ORDER BY beasiswa, id""",
    "exclusivity": """
MATCH (a:Scholarship)-[e:EXCLUSIVE_WITH]->(b:Scholarship)
RETURN a.id AS beasiswa_a, b.id AS beasiswa_b, e.reason AS alasan, e.source AS sumber, e.locator AS lokasi
ORDER BY beasiswa_a, beasiswa_b""",
}


def _cell(v) -> str:
    if v is None:
        return ""
    if isinstance(v, list):                      # daftar sumber -> "S01|S02" seperti di CSV
        return "|".join(str(x) for x in v)
    return str(v)


def export(run) -> dict:
    kb = {}
    for t, q in EXPORT.items():
        kb[t] = [{k: _cell(v) for k, v in row.items()} for row in run(q, {})]
    return kb


# ----------------------------------------------------------------- CLI ---
def neo4j_runner(uri: str, user: str, password: str):
    from neo4j import GraphDatabase
    driver = GraphDatabase.driver(uri, auth=(user, password))

    def run(q, params):
        records, _, _ = driver.execute_query(q, params, database_="neo4j")
        return [r.data() for r in records]
    return driver, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["load", "export"])
    ap.add_argument("--uri", default="bolt://localhost:7687")
    ap.add_argument("--user", default="neo4j")
    ap.add_argument("--password", required=True)
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--out", default=str(ROOT / "engine" / "facts.pl"))
    ap.add_argument("--periode", type=int, default=2026, help="periode_aktif/1 yang ditulis ke facts.pl")
    a = ap.parse_args()
    driver, run = neo4j_runner(a.uri, a.user, a.password)
    try:
        if a.cmd == "load":
            kb = load_csv(a.data)
            errs = validate(kb)
            if errs:
                raise SystemExit("Data tidak valid:\n  " + "\n  ".join(errs))
            for stmt in (ROOT / "kb" / "schema.cypher").read_text().split(";"):
                body = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("//")).strip()
                if body:
                    run(body, {})
            load(run, kb)
            print("Selesai memuat", {t: len(v) for t, v in kb.items()})
        else:
            kb = export(run)
            Path(a.out).write_text(build_facts(kb, origin=f"Neo4j {a.uri}", period=a.periode), encoding="utf-8")
            print("facts.pl ditulis ke", a.out)
    finally:
        driver.close()


if __name__ == "__main__":
    main()
