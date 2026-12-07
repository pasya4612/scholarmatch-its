from html import escape
from svgkit import SVG

s = SVG(1040, 440)
C = {"Scholarship": ("#fde7a9", "#c99a1e"), "Requirement": ("#d8efd6", "#4c9a52"),
     "Disjunctive": ("#b9e0b5", "#3d7f42"), "Provider": ("#d6e5f6", "#4f7fb8"),
     "Attribute": ("#e8ecf0", "#7a8794"), "Source": ("#f9dccb", "#c97a4a"),
     "Region": ("#d5eef0", "#3f8f95")}
H = 34


def node(x, y, w, kind, name, sub=None):
    fill, stroke = C[kind]
    s.rect(x, y, w, H, fill, stroke, rx=8)
    tag = ":Requirement:Disjunctive" if kind == "Disjunctive" else f":{kind}"
    s.text(x + 7, y + 12, tag, 7.8, anchor="start", color="#4b5a69")
    s.text(x + 7, y + 26, name, 9.2, anchor="start", bold=True)
    if sub:
        s.text(x + w - 6, y + 12, sub, 7.8, anchor="end", color="#4b5a69")


def edge(d, label, lx, ly, anchor="middle"):
    s.path(d, width=1.1)
    s.text(lx, ly, label, 7.7, anchor=anchor, color="#3c4b5a")


# --- Bakti BCA
node(20, 180, 150, "Scholarship", "Beasiswa Bakti BCA", "periode 2026")
node(20, 22, 160, "Provider", "PT Bank Central Asia")
node(212, 22, 160, "Source", "S01 Buku Saku Beasiswa")
node(222, 86, 160, "Requirement", "BCA-03  usia ≤ 21", "@2025-12-31")
node(222, 142, 160, "Requirement", "BCA-06  semester = 3")
node(222, 250, 160, "Disjunctive", "BCA-KAT  salah satu")
node(446, 86, 106, "Attribute", "usia")
node(446, 142, 106, "Attribute", "semester")
kids = [(206, "BCA-09  ipk ≥ 3.00"), (244, "BCA-10  sktm = true"), (290, "BCA-11  ipk ≥ 3.25"),
        (328, "BCA-12  sertifikat"), (374, "BCA-13  prestasi ≥ prov.")]
for y, t in kids:
    node(470, y, 140, "Requirement", t)

edge("M60,180 V58", "PROVIDED_BY", 66, 125, "start")
edge("M170,188 C198,188 198,103 220,103", "", 0, 0)
edge("M170,197 C204,197 204,159 220,159", "", 0, 0)
edge("M170,206 C198,206 198,267 220,267", "", 0, 0)
s.text(192, 136, "HAS_REQUIREMENT", 7.7, anchor="end", color="#3c4b5a")
edge("M302,86 V58", "SOURCED_FROM", 307, 75, "start")
edge("M382,103 H444", "ON_ATTRIBUTE", 413, 97)
edge("M382,159 H444", "ON_ATTRIBUTE", 413, 153)
for i, (y, _) in enumerate(kids):
    y0 = 256 + i * 5.5
    cy = y + 17
    edge(f"M382,{y0} C426,{y0} 426,{cy} 468,{cy}", "", 0, 0)
s.text(302, 298, "ALTERNATIVE {branch}", 7.7, color="#3c4b5a")
for y0, y1, lab in [(208, 276, "finansial"), (292, 360, "akademik"), (376, 406, "non_akademik")]:
    s.add(f'<path d="M614,{y0} h5 V{y1} h-5" fill="none" stroke="#7a8794" stroke-width="1"/>')
    s.text(624, (y0 + y1) / 2 + 3, lab, 7.6, anchor="start", color="#3c4b5a", italic=True)

# --- hierarki wilayah
s.rect(688, 10, 342, 222, "#f7fbfc", "#dbe3ec", rx=8)
node(698, 22, 150, "Scholarship", "Beasiswa Kaltim Tuntas")
node(698, 76, 150, "Requirement", "TKT-02  domisili dalam")
node(698, 188, 150, "Scholarship", "Tuntas Kutai Timur")
node(698, 132, 150, "Requirement", "TKU-01  domisili dalam")
node(900, 22, 122, "Region", "Indonesia")
node(900, 76, 122, "Region", "Prov. Kaltim")
node(900, 140, 122, "Region", "Kab. Kutai Timur")
edge("M773,56 V74", "HAS_REQUIREMENT", 778, 68, "start")
edge("M773,188 V168", "", 0, 0)
s.text(778, 181, "HAS_REQUIREMENT", 7.7, anchor="start", color="#3c4b5a")
edge("M848,93 H898", "REFERS_TO", 873, 87)
edge("M848,149 C873,149 873,157 898,157", "REFERS_TO", 873, 143)
edge("M961,140 V112", "PART_OF", 967, 129, "start")
edge("M961,76 V58", "PART_OF", 967, 69, "start")

# --- eksklusivitas & syarat yang merujuk beasiswa lain
s.rect(688, 246, 342, 186, "#fcfaf6", "#efe3d3", rx=8)
node(698, 262, 120, "Scholarship", "Pemuda Tangguh")
node(900, 262, 122, "Scholarship", "KIP Kuliah", "dana: apbn")
node(698, 384, 140, "Scholarship", "KIP-K Skema 2 LC")
node(900, 384, 122, "Requirement", "KLC-01 memuat")
s.add('<path d="M818,279 H898" fill="none" stroke="#c0392b" stroke-width="1.3" stroke-dasharray="5 3"/>')
s.text(858, 273, "EXCLUSIVE_WITH", 7, color="#c0392b")
edge("M838,401 H898", "HAS_REQ.", 868, 395)
edge("M961,384 V298", "REFERS_TO", 967, 334, "start")
s.text(967, 346, "(kip_kuliah)", 7, anchor="start", color="#5b6b7c")
s.text(700, 322, "KJMU: tanpa_sumber_dana", 7.6, anchor="start", color="#5b6b7c")
s.text(700, 334, "[apbn, apbd] → konflik dgn", 7.6, anchor="start", color="#5b6b7c")
s.text(700, 346, "KIP Kuliah diturunkan dari", 7.6, anchor="start", color="#5b6b7c")
s.text(700, 358, "fundingSource (bukan edge)", 7.6, anchor="start", color="#5b6b7c")

# legenda label node
lx, ly = 20, 352
s.text(lx, ly, "Label node:", 8, anchor="start", bold=True)
items = [("Scholarship", "Scholarship"), ("Requirement", "Requirement"), ("Disjunctive", "Disjunctive"),
         ("Provider", "Provider"), ("Attribute", "Attribute"), ("Source", "Source"), ("Region", "Region")]
for i, (k, lab) in enumerate(items):
    cx = lx + (i % 3) * 100
    cy = ly + 12 + (i // 3) * 18
    fill, stroke = C[k]
    s.rect(cx, cy, 12, 12, fill, stroke, rx=3)
    s.text(cx + 17, cy + 10, lab, 8, anchor="start")
open("kg.svg", "w").write(s.render())
print("ok")
