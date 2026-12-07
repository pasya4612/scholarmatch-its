"""Bangun ABox dari data/*.csv, gabungkan dengan TBox, lalu jalankan HermiT.

    python -m ontology.build_and_reason

Keluaran:
  ontology/scholarmatch-kb.ttl   (TBox + ABox, dibuka di Protégé)
  ontology/scholarmatch-kb.owl   (RDF/XML, dipakai Owlready2/HermiT)
  ontology/reasoning-report.txt  (hasil konsistensi & inferensi)
"""
from __future__ import annotations

from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, XSD

from kb.kbdata import load_csv

ROOT = Path(__file__).resolve().parents[1]
SM = Namespace("http://www.semanticweb.org/rsbp-c/ontologies/2026/scholarmatch#")

PROVIDER_CLASS = {"swasta_industri": "PrivateIndustry", "pemerintah_pusat": "CentralGovernment",
                  "pemerintah_daerah": "RegionalGovernment", "yayasan": "Foundation",
                  "internal_its": "ITSInternal", "lembaga": "StateInstitution"}
PLACE_CLASS = {"negara": "Country", "provinsi": "Province", "kota": "RegencyCity",
               "kabupaten": "RegencyCity", "institusi": "Institution", "fakultas": "Faculty",
               "departemen": "Department", "prodi": "StudyProgram"}
REQ_CLASS = {"akademik": "AcademicRequirement", "administratif": "AdministrativeRequirement",
             "ekonomi": "EconomicRequirement", "dokumen": "DocumentRequirement"}
SOURCE_CLASS = {"resmi_its": "OfficialITSSource", "berita": "NewsSource"}


def iri(prefix: str, ident: str):
    return SM[f"{prefix}_{ident}"]


def build_abox(kb: dict) -> Graph:
    g = Graph()
    g.bind("", SM)
    for p in kb["providers"]:
        x = iri("prov", p["id"])
        g.add((x, RDF.type, SM[PROVIDER_CLASS[p["jenis"]]]))
        g.add((x, SM.name, Literal(p["nama"])))
    for s in kb["scholarships"]:
        x = iri("sch", s["id"])
        g.add((x, RDF.type, SM.Scholarship))
        g.add((x, SM.name, Literal(s["nama"])))
        g.add((x, SM.providedBy, iri("prov", s["penyedia"])))
        g.add((x, SM.fundingSource, Literal(s["sumber_dana"])))
        g.add((x, SM.bondedService, Literal(s["ikatan_dinas"] == "true", datatype=XSD.boolean)))
        g.add((x, SM.period, Literal(int(s["periode"]), datatype=XSD.integer)))
    for s in kb["sources"]:
        x = iri("src", s["id"])
        g.add((x, RDF.type, SM[SOURCE_CLASS[s["jenis"]]]))
        g.add((x, SM.name, Literal(s["judul"])))
        g.add((x, SM.url, Literal(s["url"], datatype=XSD.anyURI)))
        g.add((x, SM.accessDate, Literal(s["diakses"] + "T00:00:00", datatype=XSD.dateTime)))
    for a in kb["attributes"]:
        x = iri("attr", a["id"])
        g.add((x, RDF.type, SM.Attribute))
        g.add((x, SM.name, Literal(a["label"])))
    hier = {h["id"] for h in kb["hierarchy"]}
    for h in kb["hierarchy"]:
        x = iri("place", h["id"])
        g.add((x, RDF.type, SM[PLACE_CLASS[h["jenis"]]]))
        g.add((x, SM.name, Literal(h["label"])))
        if h["induk"]:
            g.add((x, SM.partOf, iri("place", h["induk"])))
    groups_done = set()
    for r in kb["requirements"]:
        x = iri("req", r["id"])
        sch = iri("sch", r["beasiswa"])
        g.add((x, RDF.type, SM[REQ_CLASS[r["kategori"]]]))
        g.add((x, SM.kind, Literal(r["jenis"])))
        g.add((x, SM.period, Literal(int(r["periode"]), datatype=XSD.integer)))
        g.add((x, SM.text, Literal(r["teks"])))
        for s in r["sumber"].split("|"):
            g.add((x, SM.sourcedFrom, iri("src", s)))
        if r["jenis"] != "dokumen":
            g.add((x, SM.onAttribute, iri("attr", r["atribut"])))
            g.add((x, SM.operator, Literal(r["operator"])))
            if r["nilai"]:
                g.add((x, SM.value, Literal(r["nilai"])))
            if r["param"]:
                g.add((x, SM.parameter, Literal(r["param"])))
            if r["operator"] in ("dalam", "tidak_dalam"):
                for v in r["nilai"].split("|"):
                    if v in hier:
                        g.add((x, SM.refersTo, iri("place", v)))
            if r["operator"] == "memuat":
                g.add((x, SM.refersTo, iri("sch", r["nilai"])))
        if r["grup"]:
            gx = iri("req", r["grup"])
            if gx not in groups_done:
                groups_done.add(gx)
                g.add((gx, RDF.type, SM.DisjunctiveRequirement))
                g.add((gx, SM.kind, Literal(r["jenis"])))
                g.add((sch, SM.hasRequirement, gx))
            g.add((gx, SM.hasAlternative, x))
            g.add((x, SM.branch, Literal(r["cabang"])))
        else:
            g.add((sch, SM.hasRequirement, x))
    for e in kb["exclusivity"]:
        g.add((iri("sch", e["beasiswa_a"]), SM.exclusiveWith, iri("sch", e["beasiswa_b"])))
    return g


def main():
    kb = load_csv(ROOT / "data")
    tbox = Graph().parse(ROOT / "ontology" / "scholarmatch.ttl", format="turtle")
    abox = build_abox(kb)
    full = tbox + abox
    full.bind("", SM)
    (ROOT / "ontology" / "scholarmatch-kb.ttl").write_text(full.serialize(format="turtle"), encoding="utf-8")
    full.serialize(ROOT / "ontology" / "scholarmatch-kb.owl", format="xml")
    lines = [f"TBox: {len(tbox)} triple; ABox: {len(abox)} triple; total {len(full)} triple"]

    import owlready2 as o2
    o2.onto_path.append(str(ROOT / "ontology"))
    onto = o2.get_ontology(str((ROOT / "ontology" / "scholarmatch-kb.owl").as_uri())).load()
    ns = onto.get_namespace(str(SM))
    n_cls = len(list(onto.classes()))
    n_ind = len(set(abox.subjects(RDF.type, None)))
    with onto:
        o2.sync_reasoner_hermit(infer_property_values=True, debug=0)
    inconsistent = list(onto.world.inconsistent_classes())
    lines.append(f"Kelas: {n_cls}; individu: {n_ind}")
    lines.append("HermiT: ontologi KONSISTEN" if not inconsistent else f"HermiT: kelas tak konsisten {inconsistent}")
    lines.append("")
    for cname in ["NeedBasedScholarship", "RegionalScholarship", "DepartmentRestrictedScholarship",
                  "DomicileRestrictedScholarship", "BondedScholarship", "ScholarshipRequiringOther"]:
        c = ns[cname]
        members = sorted(i.name.removeprefix("sch_") for i in c.instances())
        lines.append(f"{cname} ({len(members)}): {', '.join(members)}")
    lines.append("")
    kip = ns["sch_kip_kuliah"]
    lines.append("exclusiveWith (inferensi simetri) kip_kuliah -> "
                 + ", ".join(sorted(x.name.removeprefix('sch_') for x in kip.exclusiveWith)))
    kutim = ns["place_kab_kutai_timur"]
    lines.append("partOf (inferensi transitif) kab_kutai_timur -> "
                 + ", ".join(sorted(x.name.removeprefix('place_') for x in kutim.partOf)))
    tel = ns["place_teknik_telekomunikasi"]
    lines.append("partOf (inferensi transitif) teknik_telekomunikasi -> "
                 + ", ".join(sorted(x.name.removeprefix('place_') for x in tel.partOf)))
    report = "\n".join(lines) + "\n"
    (ROOT / "ontology" / "reasoning-report.txt").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
