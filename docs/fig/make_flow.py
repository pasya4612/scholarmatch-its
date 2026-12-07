from svgkit import SVG

# versi potret (lebar 640) agar terbaca pada lebar teks A4
s = SVG(640, 560)
P, PH = "#7d6bb3", "#e4def6"
G, GH = "#4c9a52", "#d8efd6"
F = 10.5   # ukuran teks isi kotak

s.box(10, 10, 196, "Profil (input pengguna)", ["ipk=3.30, semester=3,", "domisili=kab_kutai_timur …"],
      head=PH, border=P, line_size=F, title_size=11.5, line_h=15.5)
s.box(222, 10, 196, "Fakta lingkup", ["jenjang=s1, jenis_pt=ptn"], head=PH, border=P, line_size=F, title_size=11.5, line_h=15.5)
s.box(434, 10, 196, "Fakta turunan", ["usia_pada(D) ← tanggal_lahir", "bagian_dari* (transitif)"],
      head=PH, border=P, line_size=F, title_size=11.5, line_h=15.5)
s.box(170, 104, 300, "nilai/3", ["gagal (bukan error) jika tidak diketahui:", "tanpa nilai default, tanpa NAF atas data mahasiswa"],
      head="#e8ecf0", border="#7a8794", line_size=F, title_size=11.5, line_h=15.5)
s.path("M108,76 C108,92 230,88 230,102")
s.path("M320,60 V102")
s.path("M532,76 C532,92 410,88 410,102")

s.box(70, 200, 500, "eval/4  — per syarat, logika Kleene", [
    "c(Id, Atribut, Operator, Nilai)  dengan operator:",
    "eq ge gt le lt antara dalam tidak_dalam kosong memuat tanpa_sumber_dana",
    "semua([...]) → konjungsi K3        salah_satu([...]) → disjungsi K3"],
    head=GH, border=G, line_size=F, title_size=11.5, line_h=15.5)
s.path("M320,170 V198")
s.path("M320,281 V302")
s.text(320, 316, "hasil tiap syarat", 9.5, color="#5b6b7c")
s.pill(150, 326, 104, 24, "t  terpenuhi", "#e6f4ec", "#1f8a4c", 10, color="#1f8a4c")
s.pill(268, 326, 104, 24, "f  gagal", "#fbeaea", "#c0392b", 10, color="#c0392b")
s.pill(386, 326, 104, 24, "u  tak diketahui", "#fdf3e1", "#b7791f", 10, color="#b7791f")
s.path("M320,350 V360 H165 V372")

s.box(40, 374, 250, "status/4", ["konjungsi K3 atas syarat wajib", "+ syarat eksklusif implisit;", "prioritas & dokumen tidak dihitung"],
      head=GH, border=G, line_size=F, title_size=11.5, line_h=15.5)
s.text(470, 384, "dicek berurutan", 9.5, color="#5b6b7c")
s.pill(330, 392, 280, 24, "ada f  →  TIDAK LAYAK", "#fbeaea", "#c0392b", 10.2, bold=True, color="#c0392b")
s.pill(330, 422, 280, 24, "ada u  →  BELUM DAPAT DIPUTUSKAN", "#fdf3e1", "#b7791f", 10.2, bold=True, color="#b7791f")
s.pill(330, 452, 280, 24, "semua t  →  LAYAK", "#e6f4ec", "#1f8a4c", 10.2, bold=True, color="#1f8a4c")
s.path("M290,430 H328")

s.box(40, 486, 570, "Penjelasan", ["jejak per syarat + sumber  ·  data_kurang/3  ·  data_berpengaruh/2  ·  konflik/3"],
      head="#f9dccb", border="#c97a4a", line_size=F, title_size=11.5, line_h=15.5)
s.path("M165,456 V484")
# what-if
s.path("M40,520 H22 V135 H168", dashed=True)
s.text(16, 330, "what-if (CQ6): semester+1, tanggal +6 bulan, IPK tetap", 9.6, color="#2f3e4e")
s.parts[-1] = s.parts[-1].replace("<text ", '<text transform="rotate(-90 16 330)" ', 1)

open("flow.svg", "w").write(s.render())
print("ok")
