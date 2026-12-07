"""Uji negatif aksioma OWL: setiap pelanggaran harus membuat HermiT melapor inkonsisten."""
from pathlib import Path
import tempfile
from rdflib import Graph, Namespace, RDF
import owlready2 as o2

ROOT = Path(__file__).resolve().parents[1]
SM = Namespace("http://www.semanticweb.org/rsbp-c/ontologies/2026/scholarmatch#")
KASUS = {
    "exclusiveWith refleksif (Irreflexive)": [(SM.sch_kip_kuliah, SM.exclusiveWith, SM.sch_kip_kuliah)],
    "syarat sekaligus Akademik dan Ekonomi (AllDisjointClasses)": [(SM["req_DBP-03"], RDF.type, SM.EconomicRequirement)],
    "dua penyedia berbeda jenis (Functional providedBy + disjoint)": [(SM.sch_djarum_plus, SM.providedBy, SM.prov_brin)],
    "mahasiswa layak & tidak layak sekaligus (AllDisjointProperties)": [
        (SM.mhs_x, RDF.type, SM.Student), (SM.mhs_x, SM.isEligibleFor, SM.sch_zte),
        (SM.mhs_x, SM.isNotEligibleFor, SM.sch_zte)],
}
base = Graph().parse(ROOT / "ontology" / "scholarmatch-kb.ttl", format="turtle")
for nama, triples in KASUS.items():
    g = Graph(); g += base
    for t in triples: g.add(t)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "neg.owl"; g.serialize(f, format="xml")
        w = o2.World(); onto = w.get_ontology(f.as_uri()).load()
        try:
            with onto: o2.sync_reasoner_hermit(w, debug=0)
            hasil = "TIDAK terdeteksi"
        except o2.OwlReadyInconsistentOntologyError:
            hasil = "inkonsisten (terdeteksi)"
    print(f"- {nama}: {hasil}")
