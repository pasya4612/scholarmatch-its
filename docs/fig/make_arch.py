from svgkit import SVG

# versi potret (lebar 640) agar terbaca pada lebar teks A4
s = SVG(640, 640)
F, T, LH = 10, 11.2, 15

s.rect(4, 4, 632, 312, "#eaf2fb", "#c9dcf1")
s.text(14, 22, "KNOWLEDGE LAYER", 10, anchor="start", color="#3c6aa3", bold=True)
s.text(128, 22, "offline · diperbarui per periode beasiswa", 9.2, anchor="start", color="#5b6b7c")
s.rect(4, 326, 632, 310, "#fdf1e6", "#f3d6bb")
s.text(14, 344, "REASONING LAYER", 10, anchor="start", color="#b5651d", bold=True)
s.text(126, 344, "per permintaan · profil tidak disimpan", 9.2, anchor="start", color="#5b6b7c")

B, BH = "#4f7fb8", "#d6e5f6"
kw = dict(line_size=F, title_size=T, line_h=LH)
s.box(14, 40, 180, "Sumber resmi", ["Buku Saku Beasiswa ITS,", "laman penyelenggara"], head="#f9dccb", border="#c97a4a", **kw)
s.box(222, 40, 184, "data/*.csv", ["requirements, scholarships,", "providers, sources, attributes,", "hierarchy, scales, exclusivity"],
      head="#fde7a9", border="#c99a1e", **kw)
s.box(446, 40, 180, "Neo4j 5", ["kb/neo4j_io.py load", "202 node · 340 relasi", "uniqueness constraint"], head=BH, border=B, **kw)
s.box(446, 166, 180, "engine/facts.pl", ["snapshot fakta KB", "418 klausa fakta"], head="#d8efd6", border="#4c9a52", **kw)
s.box(222, 166, 196, "OWL 2 (Protégé)", ["TBox 36 kelas", "ABox 190 individu"], head="#e4def6", border="#7d6bb3", **kw)
s.box(222, 250, 196, "HermiT", ["konsisten; 6 kelas terdefinisi"], head="#e4def6", border="#7d6bb3", **kw)
s.box(14, 150, 180, "Pengujian", ["plunit: 26 uji aturan", "round-trip Cypher:", "418 klausa identik", "uji negatif OWL: 4/4", "pelanggaran terdeteksi"],
      head="#e8ecf0", border="#7a8794", **kw)

s.path("M194,74 H220")
s.path("M406,74 H444"); s.text(425, 68, "validate()", 8.4)
s.path("M536,119 V164"); s.text(542, 146, "export (Cypher)", 9, anchor="start")
s.path("M380,119 C380,150 410,190 444,196", dashed=True); s.text(400, 140, "export_facts", 8.6, anchor="start")
s.text(400, 151, "(tanpa server)", 8.6, anchor="start")
s.path("M300,119 V164"); s.text(306, 146, "ABox", 9, anchor="start")
s.path("M320,229 V248")

# reasoning layer
s.box(222, 362, 404, "SWI-Prolog 9", ["rules.pl: nilai/3, eval/4 (Kleene K3), status/4,",
                                       "konflik/3, data_kurang/3, semester_berikutnya/2",
                                       "cq.pl: CQ1–CQ7, jelaskan/2, laporan_json/2"],
      head="#d8efd6", border="#4c9a52", **kw)
s.box(14, 362, 180, "Keluaran", ["status 3 nilai", "jejak aturan + sumber", "data kurang, konflik,", "semester depan"],
      head="#d8efd6", border="#4c9a52", **kw)
s.path("M536,226 V360"); s.text(542, 300, "consult", 9, anchor="start")
s.path("M222,400 H196")
s.box(14, 508, 160, "Pengguna", ["browser,", "isi profil"], head="#e4def6", border="#7d6bb3", **kw)
s.box(200, 508, 196, "Flask UI", ["app/server.py", "form dari kosakata atribut", "server single-thread"], head="#f9dccb", border="#c97a4a", **kw)
s.box(422, 508, 204, "Bridge (PySwip)", ["app/bridge.py", "JSON masuk / keluar", "satu lock untuk Prolog"], head="#f9dccb", border="#c97a4a", **kw)
s.add('<path d="M174,546 H198" fill="none" stroke="#2f3e4e" stroke-width="1.2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>')
s.add('<path d="M396,546 H420" fill="none" stroke="#2f3e4e" stroke-width="1.2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>')
s.add('<path d="M524,508 V451" fill="none" stroke="#2f3e4e" stroke-width="1.2" marker-start="url(#arrow)" marker-end="url(#arrow)"/>')
s.text(530, 484, "laporan_json/2", 9, anchor="start")
s.text(320, 626, "Status ditentukan aturan generik; tidak ada aturan khusus per beasiswa.", 9, color="#5b6b7c")

open("arch.svg", "w").write(s.render())
print("ok")
