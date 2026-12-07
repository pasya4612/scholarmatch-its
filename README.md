# ScholarMatch ITS — Rule-Based Scholarship Eligibility Reasoning

Final Project RSBP (C) · tahap **Model & Build**.
Sistem berbasis pengetahuan yang menentukan status kelayakan mahasiswa S1 ITS
(layak / tidak layak / belum dapat diputuskan) terhadap beasiswa, lengkap dengan
jejak aturan, data yang kurang, dan sumber setiap syarat.

## Arsitektur singkat

```
data/*.csv ──validate──> Neo4j (kb/neo4j_io.py load)  ──export──┐
     │                                                          ├──> engine/facts.pl
     └────────────── kb/export_facts.py (tanpa server) ─────────┘          │
ontology/scholarmatch.ttl + ABox dari CSV ──> HermiT (konsistensi, klasifikasi)
engine/rules.pl + engine/cq.pl (SWI-Prolog) <── app/bridge.py (PySwip) <── app/server.py (Flask)
```

## Struktur

| Folder | Isi |
|---|---|
| `data/` | KB tabular: beasiswa, syarat (atribut, operator, nilai, periode, sumber), penyedia, sumber, kosakata atribut, hierarki wilayah/unit, skala ordinal, eksklusivitas |
| `ontology/` | TBox OWL 2 (`scholarmatch.ttl`), pembangun ABox + HermiT, uji negatif aksioma |
| `kb/` | validasi data, penulis fakta Prolog, skema & skrip Cypher Neo4j |
| `engine/` | `rules.pl` (rule base generik), `cq.pl` (CQ1–CQ7 + penjelasan + JSON), `scenarios.pl`, `tests.pl` (plunit), `demo.pl` |
| `app/` | jembatan PySwip dan antarmuka web Flask |
| `tests/` | uji round-trip Cypher (CSV → graph → facts.pl) |

## Menjalankan

Prasyarat: SWI-Prolog 9.x, Python 3.11+, (opsional) Neo4j 5 Community, Java 11+ untuk HermiT.

```bash
pip install -r requirements.txt
python -m kb.export_facts                   # CSV -> engine/facts.pl (+ validasi)
swipl -g run_tests -t halt engine/tests.pl  # 26 uji unit aturan
swipl engine/demo.pl                        # skenario S1–S5 dan CQ1–CQ7
python -m app.server                        # http://127.0.0.1:5000
```

Jalur Neo4j (sumber fakta utama):

```bash
python -m kb.neo4j_io load   --password <pw>   # skema + data ke Neo4j
python -m kb.neo4j_io export --password <pw>   # Neo4j -> engine/facts.pl
```

Ontologi:

```bash
python -m ontology.build_and_reason   # menulis scholarmatch-kb.ttl/.owl + reasoning-report.txt
python -m ontology.negative_tests     # pelanggaran aksioma harus terdeteksi
```

## Menambah beasiswa / periode baru

Tambahkan baris di `data/requirements.csv` (kolom `periode` diisi tahun baru) dan
`data/scholarships.csv`, jalankan `load`, lalu `export --periode <tahun>`. Rule base tidak
berubah; `periode_aktif/1` di `facts.pl` menentukan syarat periode mana yang dievaluasi.
