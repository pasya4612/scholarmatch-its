"""Membangun laporan Model & Build (HTML -> PDF via Chrome headless)."""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs"
OUT = DOC / "report"

# ------------------------------------------------------------------ helpers
_tables = [0]
_figs = [0]


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def between(rel: str, start: str, end: str | None, include_end=True) -> str:
    lines = read(rel).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    if end is None:
        return "\n".join(lines[i:])
    j = i if start == end else next(k for k in range(i + 1, len(lines)) if end in lines[k])
    return "\n".join(lines[i:j + 1] if include_end else lines[i:j])


def hl(code: str, lang: str) -> str:
    out = []
    in_block = False
    for line in code.split("\n"):
        if lang == "prolog" and (in_block or line.lstrip().startswith("/*")):
            in_block = "*/" not in line
            out.append(f'<span class="c">{esc(line)}</span>')
            continue
        e = esc(line)
        mark = {"prolog": "%", "ttl": "#", "cypher": "//", "text": None, "py": "#"}.get(lang)
        if mark:
            idx, q = -1, False
            for k, ch in enumerate(line):
                if ch == "'" or ch == '"':
                    q = not q
                if not q and line.startswith(mark, k):
                    idx = k
                    break
            if idx >= 0:
                e = esc(line[:idx]) + f'<span class="c">{esc(line[idx:])}</span>'
        out.append(e)
    return "\n".join(out)


def code(src: str, lang="prolog", title: str | None = None, cls="") -> str:
    t = f'<div class="code-title">{esc(title)}</div>' if title else ""
    return f'<div class="code {cls}">{t}<pre>{hl(src.strip(chr(10)), lang)}</pre></div>'


_keys: dict[str, int] = {}


def table(caption: str, header: list[str], rows: list[list[str]], widths: list[str] | None = None,
          cls="", key: str | None = None) -> str:
    _tables[0] += 1
    if key:
        _keys["T:" + key] = _tables[0]
    cols = "".join(f'<col style="width:{w}">' for w in widths) if widths else ""
    th = "".join(f"<th>{h}</th>" for h in header)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return (f'<div class="tbl {cls}"><div class="tcap">Tabel {_tables[0]}. {caption}</div>'
            f'<table><colgroup>{cols}</colgroup><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')


def figure(inner: str, caption: str, cls="", key: str | None = None) -> str:
    _figs[0] += 1
    if key:
        _keys["G:" + key] = _figs[0]
    return f'<figure class="{cls}">{inner}<figcaption>Gambar {_figs[0]}. {caption}</figcaption></figure>'


def svg(name: str) -> str:
    s = (DOC / "fig" / name).read_text(encoding="utf-8")
    return re.sub(r'width="\d+" height="\d+"', 'width="100%"', s, count=1)


def tag(t):  # inline code
    return f"<code>{esc(t)}</code>"


# ------------------------------------------------------------------ content
CSS = """
@page { size: A4; margin: 21mm 21mm 20mm 23mm; }
* { box-sizing: border-box; }
html { font-family: Poppins, 'DejaVu Sans', sans-serif; font-size: 9.6pt; color: #1d2733; }
body { margin: 0; line-height: 1.58; }
p { margin: 0 0 7pt; text-align: justify; }
h1 { font-size: 13.5pt; margin: 16pt 0 7pt; break-after: avoid; color: #111; }
h2 { font-size: 10.8pt; margin: 12pt 0 5pt; break-after: avoid; color: #111; }
h1 + h2 { margin-top: 6pt; }
ul, ol { margin: 0 0 7pt; padding-left: 15pt; } li { margin: 0 0 2.5pt; text-align: justify; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8pt; background: #eef2f6; padding: 0.5pt 2.5pt; border-radius: 2pt; }
.code { margin: 4pt 0 9pt; break-inside: avoid; }
.code.long { break-inside: auto; }
.code-title { font-size: 7.6pt; color: #5b6b7c; margin-bottom: 1.5pt; font-weight: 600; }
.code pre { margin: 0; font-family: 'DejaVu Sans Mono', monospace; font-size: 7.3pt; line-height: 1.36;
  background: #f5f7fa; border-left: 2.4pt solid #63b2db; padding: 5pt 7pt; white-space: pre-wrap; word-break: break-word; }
.code .c { color: #6f7f8f; font-style: italic; }
.tbl { margin: 5pt 0 10pt; }
.tcap { font-size: 8.4pt; font-style: italic; text-align: center; margin-bottom: 3pt; color: #333; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.2pt; line-height: 1.42; }
th { background: #63b2db; color: #0d1b26; font-weight: 700; text-align: left; }
th, td { border: 0.6pt solid #3a3f44; padding: 2.6pt 4.5pt; vertical-align: top; }
tr { break-inside: avoid; }
td code { font-size: 7.4pt; }
.kv td:first-child { font-weight: 600; width: 27%; background: #f3f8fc; }
figure { margin: 6pt 0 11pt; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; }
figcaption { font-size: 8.4pt; font-style: italic; margin-top: 3pt; color: #333; }
.note { font-size: 8.4pt; color: #45525f; }
.callout { border: 0.6pt solid #b9d9ec; background: #f2f8fc; padding: 6pt 9pt; margin: 4pt 0 10pt; break-inside: avoid; }
.callout p:last-child { margin-bottom: 0; }
.ok { color: #1f7a44; font-weight: 600; } .no { color: #b03a2e; font-weight: 600; } .un { color: #a96d14; font-weight: 600; }
.toc { margin: 2pt 0 12pt; } .toc div { display: flex; font-size: 9.4pt; line-height: 1.75; }
.toc .t { flex: 0 0 auto; } .toc .d { flex: 1; border-bottom: 0.8pt dotted #9aa6b2; margin: 0 4pt 4.5pt; }
.toc .sub { padding-left: 14pt; font-size: 8.9pt; }
.pb { break-before: page; }
.small { font-size: 8.4pt; }
.ref p { text-align: left; padding-left: 18pt; text-indent: -18pt; font-size: 8.6pt; margin-bottom: 4pt; }
.twocol { display: flex; gap: 10pt; } .twocol > div { flex: 1; }
.k3 td, .k3 th { text-align: center; width: 25%; }
.compact table { font-size: 7.3pt; } .compact td, .compact th { padding: 2.2pt 3pt; }
p.l, .callout li { text-align: left; }
@page wide { size: A4 landscape; margin: 14mm 17mm 17mm 17mm; }
figure.landscape { page: wide; margin: 0; display: flex; flex-direction: column; justify-content: center; height: 176mm; }
figure.landscape svg { width: 100%; height: auto; max-height: 162mm; }
figure.shot img { width: 101mm; border: 0.6pt solid #c9d3dd; }
"""

COVER = """<!doctype html><html lang="id"><head><meta charset="utf-8"><style>
@page { size: A4; margin: 0; }
body { margin: 0; font-family: Poppins, sans-serif; color: #111; }
.page { width: 210mm; height: 297mm; display: flex; flex-direction: column; align-items: center; text-align: center; }
h1 { font-size: 17pt; margin: 38mm 0 0; line-height: 1.35; font-weight: 700; }
.t2 { font-size: 12.5pt; margin-top: 12mm; font-weight: 600; color: #234; max-width: 150mm; line-height: 1.4; }
img { width: 76mm; margin-top: 22mm; }
.names { margin-top: 30mm; font-size: 12pt; font-weight: 700; line-height: 1.55; }
.foot { margin-top: auto; margin-bottom: 26mm; font-size: 10.5pt; color: #333; line-height: 1.5; }
</style></head><body><div class="page">
<h1>Rekayasa Sistem Berbasis Pengetahuan (C)<br>Model &amp; Build Final Project</h1>
<div class="t2">ScholarMatch ITS: Rule-Based Scholarship Eligibility Reasoning</div>
<img src="LOGO">
<div class="names">Reza Afzaal Faizullah Taqy - 5025241051<br>Muhammad Hilbran Akmal - 5025241052<br>
Ary Pasya Fernanda - 5025241053<br>Jason Kumarkono - 5025241105</div>
<div class="foot">Departemen Teknik Informatika<br>Institut Teknologi Sepuluh Nopember<br>Desember 2026</div>
</div></body></html>"""


def body(toc_pages: dict[str, str]) -> str:
    _tables[0] = 0
    _figs[0] = 0
    P = []
    a = P.append

    def toc_line(key, text, sub=False):
        pg = toc_pages.get(key, "")
        return f'<div class="{"sub" if sub else ""}"><span class="t">{text}</span><span class="d"></span><span>{pg}</span></div>'

    toc_items = [("I", "I. Ringkasan dan Perubahan dari Proposal"),
                 ("II", "II. Knowledge Acquisition: Verifikasi dan Normalisasi"),
                 ("III", "III. Representasi Pengetahuan"),
                 ("III.1", "III.1 Ontologi OWL 2", True), ("III.2", "III.2 Knowledge graph Neo4j", True),
                 ("III.3", "III.3 Syarat sebagai term Prolog", True),
                 ("IV", "IV. Aturan dan Mekanisme Inferensi"),
                 ("V", "V. Implementasi Sistem"),
                 ("VI", "VI. Demonstrasi Inferensi"),
                 ("VII", "VII. Rencana Tahap Test &amp; Evaluate"),
                 ("REF", "Referensi"), ("LA", "Lampiran A. Rule base lengkap (engine/rules.pl)"),
                 ("LB", "Lampiran B. Keluaran pengujian")]
    a('<h1 style="margin-top:0">Daftar Isi</h1><div class="toc">' +
      "".join(toc_line(k, t, *(rest)) for k, t, *rest in toc_items) + "</div>")

    # ================================================================ I
    a('<h1 id="I">I. Ringkasan dan Perubahan dari Proposal</h1>')
    a("<p>Timeline proyek meminta tiga keluaran pada tahap Model &amp; Build: representasi pengetahuan, aturan, "
      "dan implementasi. Ketiganya sudah berjalan <i>end-to-end</i>. Syarat beasiswa disimpan sebagai data "
      "berparameter periode, dimuat ke knowledge graph dan ontologi, lalu dievaluasi oleh satu rule base generik "
      "di SWI-Prolog yang dipanggil dari aplikasi web. Semua angka di dokumen ini adalah keluaran eksekusi kode "
      "di repositori, bukan perkiraan.</p>")
    a(table("Capaian tahap ini terhadap persyaratan Opsi A", ["Persyaratan (instruksi FP)", "Capaian"], [
        ["Representasi formal", "Ontologi OWL 2: 36 kelas, 190 individu, konsisten menurut HermiT. Knowledge graph "
         "berskema Neo4j: skrip pemuatan menghasilkan 202 node dan 340 relasi. Production rules SWI-Prolog: satu rule base generik (213 baris) dan predikat CQ."],
        ["Reasoning yang dapat didemonstrasikan dan dijelaskan", "Evaluasi tiga nilai (Kleene), fakta turunan, hierarki "
         "transitif, eksklusivitas, dan penalaran hipotetis. Setiap kesimpulan disertai jejak syarat dan sumbernya."],
        ["&gt; 5 competency questions", "7 CQ (CQ1–CQ7) terimplementasi sebagai predikat Prolog (Tabel {{T:cq}})."],
        ["&gt; 3 skenario inferensi", "5 skenario: S1–S4 dari proposal dan S5 untuk hierarki dan usia turunan (bagian VI)."],
        ["&gt; 10 test cases", "26 uji unit aturan, semuanya lulus. Dua belas kasus ground truth untuk evaluasi "
         "dijalankan pada tahap Test &amp; Evaluate."],
        ["Cakupan KB min. 50 fakta/instance", "17 beasiswa terverifikasi, 97 node syarat, 418 klausa fakta Prolog."],
    ], ["30%", "70%"]))
    a("<p>Verifikasi ulang syarat ke Buku Saku Beasiswa ITS menemukan pola yang tidak bisa diwakili oleh rencana awal "
      "(atribut, operator, nilai, periode). Tabel {{T:ubah}} merangkum perubahan yang diambil; alasannya dirinci di bagian II.</p>")
    a(table("Perubahan terhadap proposal", ["Aspek", "Proposal", "Model &amp; Build", "Alasan"], key="ubah", rows=[
        ["Bentuk syarat", "(atribut, operator, nilai, periode)", "ditambah jenis (wajib / prioritas / dokumen), "
         "parameter, dan grup disjungtif", "ada syarat \"diutamakan\", kategori alternatif, dan skor bahasa setara"],
        ["Domisili, departemen", "string", "entitas berhierarki dengan <i>partOf</i> transitif",
         "\"domisili Kaltim\" harus terpenuhi oleh Kab. Kutai Timur; prodi Teknik Telekomunikasi ada di Departemen Teknik Elektro [4]"],
        ["Usia", "atribut <i>age</i> diisi pengguna", "diturunkan dari tanggal lahir terhadap tanggal acuan syarat",
         "Bakti BCA memakai acuan 31 Desember 2025"],
        ["Eksklusivitas", "relation <i>exclusiveWith</i>", "empat sumber konflik: larangan umum, sumber dana, "
         "<i>exclusiveWith</i> eksplisit, ketentuan beasiswa yang sedang diterima",
         "sumber hanya menyebut satu pasangan eksplisit; konflik lain diturunkan dari syarat"],
        ["Jenis penyedia", "Bank Indonesia dihitung swasta/industri", "Bank Indonesia dan BAZNAS sebagai lembaga "
         "(<i>StateInstitution</i>)", "keduanya lembaga negara, bukan industri"],
        ["Interface", "ditentukan di tahap ini", "Flask, server single-thread", "PySwip tidak thread-safe [12]"],
        ["Skenario", "S1–S4", "S1–S4 ditambah S5; profil S3 dilengkapi",
         "data S3 di proposal membuat sistem meminta tiga data, bukan hanya IPK (bagian VI)"],
    ], widths=["15%", "20%", "33%", "32%"]))

    # ================================================================ II
    a('<h1 id="II">II. Knowledge Acquisition: Verifikasi dan Normalisasi</h1>')
    a("<h2>II.1 Sumber dan subset yang dimuat</h2>")
    a("<p class='l'>Verifikasi dilakukan terhadap Buku Saku Beasiswa ITS yang dipublikasikan di laman ITS [1], sumber utama "
      "pada proposal. Tahap ini memuat 17 beasiswa yang syaratnya sudah dicek ulang. Beasiswa dipilih agar setiap pola "
      "syarat pada Tabel {{T:pola}} terwakili dan skenario S1–S4 dapat dijalankan. Syarat Djarum Beasiswa Plus periode "
      "2026/2027 dikonfirmasi dengan sumber kedua [2]. Pengumuman periode sebelumnya di laman Departemen Matematika ITS "
      "masih mencantumkan IPK minimum 3,20 [3]; ini contoh nyata mengapa syarat disimpan per periode dan tidak ditimpa.</p>")
    a(table("Isi knowledge base pada tahap ini", ["Komponen", "Isi"], [
        ["Beasiswa", "17: swasta/industri 5, pemerintah daerah 4, lembaga 3, pemerintah pusat 2, internal ITS 2, yayasan 1"],
        ["Syarat", "97 node syarat: 83 atomik yang dievaluasi (79 wajib, 4 prioritas; 12 di antaranya anggota 3 grup "
         "disjungtif) dan 11 syarat dokumen/komitmen"],
        ["Kategori syarat atomik", "administratif 41, akademik 32, ekonomi 10"],
        ["Kosakata", "30 atribut (27 diisi pengguna, 2 fakta lingkup, 1 turunan); 2 skala ordinal dengan 12 nilai"],
        ["Hierarki", "12 wilayah, 17 unit akademik, 27 relasi <i>bagian_dari</i>"],
        ["Provenance", "2 sumber; setiap syarat punya minimal satu sumber (98 relasi SOURCED_FROM)"],
        ["Eksklusivitas eksplisit", "1 pasangan: Pemuda Tangguh – KIP Kuliah"],
    ], ["27%", "73%"], cls="kv"))
    a("<h2>II.2 Pola syarat yang ditemukan</h2>")
    a(table("Pola syarat dan representasinya", ["Pola", "Contoh di sumber", "Representasi"], key="pola", rows=[
        ["Preferensi", "BI Reguler: \"diutamakan semester 4\", \"diutamakan keluarga prasejahtera\"",
         "jenis = <code>prioritas</code>; dievaluasi dan ditampilkan, tidak memengaruhi status"],
        ["Kategori alternatif", "Bakti BCA: bantuan finansial / prestasi akademis / prestasi non-akademis",
         "grup disjungtif <code>salah_satu</code>; tiap cabang berupa konjungsi"],
        ["Skor setara", "BI Unggulan: TOEFL 500, iBT 61, CBT 173, atau IELTS 6,0", "grup disjungtif, satu cabang per tes"],
        ["Usia per tanggal acuan", "Bakti BCA: \"masih berusia 21 tahun per 31 Desember 2025\"",
         "<code>usia_pada(2025-12-31) ≤ 21</code>, diturunkan dari tanggal lahir"],
        ["Skala ordinal", "ZTE: tidak ada nilai di bawah B", "<code>nilai_terendah ≥ B</code> pada skala A &gt; AB &gt; B &gt; BC &gt; C &gt; D &gt; E"],
        ["Unit akademik berjenjang", "ZTE: Teknik Telekomunikasi, Teknik Elektro, Sistem Informasi",
         "operator <code>dalam</code> dengan <code>bagian_dari*</code> (prodi → departemen → fakultas)"],
        ["Wilayah berjenjang", "Kaltim Tuntas (provinsi) dan Tuntas Kutai Timur (kabupaten)", "operator <code>dalam</code> dengan <code>bagian_dari*</code>"],
        ["Larangan menurut sumber dana", "KJMU: tidak menerima bantuan pendidikan APBN/APBD lain", "operator <code>tanpa_sumber_dana</code>"],
        ["Mensyaratkan beasiswa lain", "KIP-K Skema 2 Living Cost: harus penerima KIP-K Skema 2", "operator <code>memuat</code>"],
        ["Dokumen/komitmen", "BI: bersedia aktif di GenBI; IKOMA: menandatangani SPTJM",
         "jenis = <code>dokumen</code>; checklist, tidak dievaluasi otomatis"],
        ["Syarat lingkup", "\"mahasiswa S1\", \"perguruan tinggi negeri\"", "fakta lingkup sistem: <code>jenjang = s1</code>, <code>jenis_pt = ptn</code>"],
    ], widths=["19%", "40%", "41%"]))
    a("<h2>II.3 Format normalisasi</h2>")
    a("<p>Setiap baris <code>data/requirements.csv</code> adalah satu syarat atomik. Kolom <code>grup</code> dan "
      "<code>cabang</code> hanya diisi untuk anggota disjungsi; <code>param</code> menyimpan nama skala ordinal atau "
      "tanggal acuan usia. Kolom <code>sumber</code> dan <code>lokasi</code> wajib diisi; <code>validate()</code> menolak "
      "baris tanpa sumber, atribut di luar kosakata, atau nilai wilayah/departemen yang tidak ada di hierarki.</p>")
    a(table("Contoh baris data syarat (kolom jenis, kategori, periode, teks, dan lokasi tidak ditampilkan)",
            ["id", "beasiswa", "grup / cabang", "atribut", "operator", "nilai", "param", "sumber"], [
        ["DBP-03", "djarum_plus", "–", "ipk", "ge", "3.00", "", "S01|S02"],
        ["BCA-03", "bakti_bca", "–", "usia", "le", "21", "2025-12-31", "S01"],
        ["BCA-10", "bakti_bca", "BCA-KAT / finansial", "memiliki_sktm", "eq", "true", "", "S01"],
        ["ZTE-03", "zte", "–", "nilai_terendah", "ge", "b", "nilai_huruf", "S01"],
        ["KJM-03", "kjmu", "–", "beasiswa_aktif", "tanpa_sumber_dana", "apbn|apbd", "", "S01"],
    ], cls="compact"))
    a(table("Operator dan kapan hasilnya <i>tidak diketahui</i>", ["Operator", "Arti", "Bernilai u bila"], [
        ["<code>eq</code>, <code>neq</code>", "sama / tidak sama (angka, boolean, simbol)", "atribut belum diisi"],
        ["<code>ge gt le lt</code>", "perbandingan angka, atau ordinal lewat <code>ord(Skala, Nilai)</code>", "belum diisi, atau nilai di luar skala"],
        ["<code>antara</code>", "rentang tertutup [lo, hi]", "belum diisi"],
        ["<code>dalam</code>, <code>tidak_dalam</code>", "keanggotaan dengan penutupan <code>bagian_dari*</code>", "belum diisi"],
        ["<code>kosong</code>", "tidak ada beasiswa aktif selain beasiswa yang sedang dinilai", "daftar beasiswa aktif belum diisi"],
        ["<code>memuat</code>", "daftar beasiswa aktif memuat beasiswa tertentu", "daftar beasiswa aktif belum diisi"],
        ["<code>tanpa_sumber_dana</code>", "tidak ada beasiswa aktif dengan sumber dana tertentu", "daftar belum diisi, atau beasiswa aktif tidak dikenal KB"],
    ], ["25%", "45%", "30%"]))
    a('<p class="note">Atribut kosong tidak pernah dianggap gagal. Ini membedakan "tidak memenuhi syarat" dari "data belum '
      'tersedia", seperti yang diminta contoh skenario Opsi A pada instruksi proyek.</p>')

    # ================================================================ III
    a('<h1 id="III">III. Representasi Pengetahuan</h1>')
    a("<p>Pengetahuan tetap dua lapis seperti pada proposal. Ontologi dan knowledge graph menyimpan konsep, fakta, relasi, "
      "dan provenance; production rules di Prolog mengambil keputusan. Kedua lapis dibangkitkan dari CSV yang sama, "
      "sehingga tidak ada dua salinan data yang bisa saling berbeda.</p>")
    a('<h2 id="III.1">III.1 Ontologi OWL 2</h2>')
    a("<p>TBox ditulis dalam Turtle (<code>ontology/scholarmatch.ttl</code>) dan dapat dibuka di Protégé. ABox dibangkitkan "
      "dari CSV oleh <code>ontology/build_and_reason.py</code>, lalu gabungannya diperiksa dengan reasoner HermiT [9] "
      "melalui Owlready2 [10]. Dibanding Gambar 1 pada proposal, ada empat tambahan: bentuk syarat "
      "(atomik, disjungtif, dokumen), kelas <i>Place</i> berhierarki, individu <i>Attribute</i> sebagai kosakata, dan "
      "relasi keluaran yang dideklarasikan tetapi tidak pernah disimpan (Gambar {{G:onto}}).</p>")
    a(table("Aksioma utama dan fungsinya", ["Aksioma", "Ekspresi", "Fungsi"], [
        ["exclusiveWith", "SymmetricProperty, IrreflexiveProperty", "cukup disimpan satu arah; beasiswa tidak dapat eksklusif dengan dirinya"],
        ["partOf", "TransitiveProperty", "Kab. Kutai Timur → Prov. Kaltim → Indonesia tanpa menyimpan semua pasangan"],
        ["involvesRequirement", "hasRequirement ⊑ involvesRequirement; hasRequirement ∘ hasAlternative ⊑ involvesRequirement",
         "syarat di dalam disjungsi tetap terhitung saat klasifikasi"],
        ["providedBy", "FunctionalProperty; Scholarship ⊑ =1 providedBy.Provider", "tepat satu penyedia per beasiswa"],
        ["Keterpisahan kelas", "AllDisjointClasses pada kategori syarat, bentuk syarat, dan enam jenis penyedia", "mencegah klasifikasi ganda"],
        ["Relasi keluaran", "AllDisjointProperties(isEligibleFor, isNotEligibleFor, isUndecidedFor)", "status keluaran saling eksklusif"],
        ["Kelas terdefinisi", "6 kelas dengan <i>owl:equivalentClass</i> (Gambar {{G:onto}})", "klasifikasi otomatis oleh reasoner"],
    ], ["19%", "45%", "36%"]))
    ttl = between("ontology/scholarmatch.ttl", ":exclusiveWith a owl:ObjectProperty", "rdfs:domain :Scholarship ; rdfs:range :Scholarship .")
    ttl += "\n" + between("ontology/scholarmatch.ttl", ":partOf      a owl:ObjectProperty", ":partOf      a owl:ObjectProperty")
    ttl += "\n" + between("ontology/scholarmatch.ttl", ":involvesRequirement owl:propertyChainAxiom", ":involvesRequirement owl:propertyChainAxiom")
    ttl += "\n" + between("ontology/scholarmatch.ttl", ":NeedBasedScholarship a owl:Class", "EconomicRequirement ] ) ] .")
    a(code(ttl, "ttl", "ontology/scholarmatch.ttl (cuplikan)"))
    a("<p class='l'><b>Hasil reasoning.</b> HermiT menyatakan ontologi (TBox + ABox, 1.448 triple) <span class='ok'>konsisten</span>. "
      "Klasifikasi kelas terdefinisi ditunjukkan Tabel {{T:klas}}. Reasoner juga menurunkan "
      "<code>exclusiveWith(kip_kuliah, pemuda_tangguh)</code> dari pasangan yang hanya disimpan satu arah, serta "
      "<code>partOf(kab_kutai_timur, indonesia)</code> dan <code>partOf(teknik_telekomunikasi, its)</code> lewat transitivitas.</p>")
    a(table("Klasifikasi otomatis oleh HermiT", ["Kelas terdefinisi", "Anggota hasil inferensi"], key="klas", rows=[
        ["NeedBasedScholarship (8)", "bakti_bca, bakti_erlangga, bi_reguler, brin_talenta, ikoma_ukt, kip_kuliah, kjmu, pemuda_tangguh"],
        ["RegionalScholarship (4)", "kjmu, pemuda_tangguh, tuntas_kaltim, tuntas_kutim"],
        ["DepartmentRestrictedScholarship (3)", "jurgen_dormann, synergy, zte"],
        ["DomicileRestrictedScholarship (4)", "kjmu, pemuda_tangguh, tuntas_kaltim, tuntas_kutim"],
        ["BondedScholarship (1)", "synergy"],
        ["ScholarshipRequiringOther (1)", "kipk_living_cost"],
    ], widths=["36%", "64%"]))
    a("<p>Bakti BCA masuk <i>NeedBasedScholarship</i> hanya lewat property chain karena syarat ekonominya ada di cabang "
      "\"finansial\". BI Reguler masuk karena syarat prioritas SKTM. Jadi kelas ini berarti \"mempertimbangkan kondisi "
      "ekonomi\", bukan \"mewajibkan keluarga tidak mampu\"; tafsiran ini perlu dijaga saat kelas dipakai di UI.</p>")
    a("<p><b>Uji negatif.</b> Empat pelanggaran sengaja ditambahkan ke ABox dan keempatnya dilaporkan inkonsisten oleh "
      "HermiT: <i>exclusiveWith</i> refleksif, satu syarat sekaligus akademik dan ekonomi, satu beasiswa dengan dua penyedia "
      "berbeda jenis, dan mahasiswa yang dinyatakan layak sekaligus tidak layak untuk beasiswa yang sama.</p>")
    a(figure(svg("ontology.svg"), "Ontologi ScholarMatch ITS (TBox) setelah tahap Model &amp; Build", cls="landscape", key="onto"))
    a('<div class="callout"><p><b>Mengapa keputusan kelayakan tidak dibuat di OWL.</b> OWL memakai <i>open-world '
      'assumption</i> [8]. Akibatnya ada tiga hal yang harus dikerjakan di luar reasoner DL:</p><ol>'
      "<li>Aksioma <code>AtomicRequirement ⊑ ∃sourcedFrom.Source</code> tidak mendeteksi sumber yang lupa diisi; reasoner "
      "justru menganggap ada sumber anonim. Kelengkapan provenance diperiksa oleh <code>validate()</code> dan kueri V1 di Neo4j.</li>"
      "<li>Status <i>tidak layak</i> memerlukan <i>closed-world</i> [7] atas data yang diisi dan nilai <i>u</i> yang eksplisit. "
      "Keduanya dikerjakan rule engine (bagian IV).</li>"
      "<li>HermiT hanya menerima datatype dalam OWL 2 datatype map; <code>xsd:date</code> ditolak, sehingga tanggal memakai "
      "<code>xsd:dateTime</code>.</li></ol></div>")

    a('<h2 id="III.2">III.2 Knowledge graph Neo4j</h2>')
    a("<p>Skema graph mengikuti ontologi satu-ke-satu (Tabel {{T:map}}). Bentuk syarat dibedakan dengan label kedua pada node "
      "<code>:Requirement</code>, sehingga kueri dapat memilih semua syarat atau hanya bentuk tertentu.</p>")
    a(table("Pemetaan ontologi ke Neo4j", ["OWL", "Neo4j"], key="map", rows=[
        ["Scholarship, Provider, Source, Attribute", "label <code>:Scholarship</code>, <code>:Provider</code>, <code>:Source</code>, <code>:Attribute</code>"],
        ["Atomic / Disjunctive / DocumentRequirement", "<code>:Requirement</code> dengan label kedua <code>:Atomic</code>, <code>:Disjunctive</code>, <code>:Document</code>"],
        ["Region, AcademicUnit", "<code>:Region</code>, <code>:AcademicUnit</code> (properti <code>level</code>)"],
        ["providedBy, hasRequirement, hasAlternative", "<code>PROVIDED_BY</code>, <code>HAS_REQUIREMENT</code>, <code>ALTERNATIVE {branch}</code>"],
        ["sourcedFrom, onAttribute, refersTo", "<code>SOURCED_FROM {locator}</code>, <code>ON_ATTRIBUTE</code>, <code>REFERS_TO</code>"],
        ["exclusiveWith, partOf", "<code>EXCLUSIVE_WITH {reason}</code> (dikueri tanpa arah), <code>PART_OF</code>"],
        ["data property", "properti node: <code>operator</code>, <code>value</code>, <code>param</code>, <code>kind</code>, <code>category</code>, <code>period</code>, <code>text</code>"],
        ["skala ordinal", "<code>:ScaleValue {scale, value, rank}</code>"],
    ], widths=["38%", "62%"]))
    a("<p class='l'>Skema memakai tujuh <i>uniqueness constraint</i> dan satu index pada <code>Requirement.period</code> "
      "(<code>kb/schema.cypher</code>). <i>Property existence constraint</i> hanya tersedia di Neo4j Enterprise [5], "
      "sehingga aturan \"setiap syarat punya sumber\" diperiksa sebelum pemuatan dan dengan kueri V1 setelahnya. "
      "Pemuatan memakai <code>UNWIND $rows … MERGE</code> sehingga aman dijalankan ulang (idempoten).</p>")
    a(code(between("kb/neo4j_io.py", '"req_grouped": """', 'MERGE (s)-[:HAS_REQUIREMENT]->(g)""",').replace('"req_grouped": """', "").replace('""",', ""),
           "cypher", "kb/neo4j_io.py — memuat syarat anggota disjungsi"))
    a("<p>Dari 17 beasiswa, skrip pemuatan menghasilkan 202 node (Requirement 97, Attribute 30, AcademicUnit 17, Scholarship 17, "
      "Provider 15, Region 12, ScaleValue 12, Source 2) dan 340 relasi (SOURCED_FROM 98, HAS_REQUIREMENT 85, ON_ATTRIBUTE 83, "
      "PART_OF 27, PROVIDED_BY 17, REFERS_TO 17, ALTERNATIVE 12, EXCLUSIVE_WITH 1). Ekspor dari graph ke "
      "<code>facts.pl</code> diuji <i>round-trip</i>: CSV → graph → baris → <code>facts.pl</code> menghasilkan 418 klausa fakta "
      "yang identik dengan jalur CSV langsung. Uji ini dijalankan pada engine openCypher tertanam (FalkorDB Lite) agar bisa "
      "diotomasi tanpa server; kueri yang sama dipakai untuk Neo4j 5 lewat <code>python -m kb.neo4j_io</code>.</p>")
    a("<p>Graph dipakai untuk penelusuran dan provenance, bukan untuk memutuskan kelayakan. Contoh: beasiswa mana yang "
      "syarat departemennya merujuk ke unit yang menaungi prodi Teknik Telekomunikasi.</p>")
    a(code("""MATCH (d:AcademicUnit {id:'teknik_telekomunikasi'})-[:PART_OF*0..]->(u:AcademicUnit)
MATCH (s:Scholarship)-[:HAS_REQUIREMENT]->(:Requirement)-[:ALTERNATIVE*0..1]->(r:Requirement)-[:REFERS_TO]->(u)
RETURN DISTINCT s.name AS beasiswa, u.label AS melalui ORDER BY beasiswa
// hasil: Beasiswa Jürgen Dormann | Teknik Elektro
//        Beasiswa Synergy Engineering | Teknik Elektro
//        Beasiswa ZTE Indonesia | Teknik Elektro;  Beasiswa ZTE Indonesia | Teknik Telekomunikasi""", "cypher",
           "Penelusuran hierarki di Cypher"))

    a('<h2 id="III.3">III.3 Syarat sebagai term Prolog</h2>')
    a("<p>Ekspor menulis setiap syarat sebagai satu fakta <code>syarat/6</code>. Kondisinya adalah term rekursif, "
      "sehingga syarat disjungtif tetap satu fakta dan dievaluasi oleh aturan yang sama dengan syarat atomik:</p>")
    a(code("Kondisi ::= c(Id, Atribut, Operator, Nilai)\n"
           "          | salah_satu([cabang(Label, semua([Kondisi, ...])), ...])\n"
           "Atribut ::= nama | usia_pada(date(Y,M,D))        Nilai ::= angka | simbol | [..] | ord(Skala, simbol)", "text",
           "Bentuk kondisi"))
    facts = read("engine/facts.pl").splitlines()
    pick = [l for l in facts if l.startswith(("syarat('DBP-03'", "syarat('BCA-03'", "syarat('ZTE-03'", "syarat('KJM-03'",
                                              "syarat('BCA-KAT'", "sumber_syarat('DBP-03'", "eksklusif_dengan(", "bagian_dari(kab_kutai_timur"))]
    pretty = []
    for l in pick:
        if l.startswith("syarat('BCA-KAT'"):
            l = (l.replace("salah_satu([", "salah_satu([\n    ").replace("])),cabang(", "])),\n    cabang(")
                 .replace("cabang(non_akademik,semua([", "cabang(non_akademik,semua([\n        "))
        pretty.append(l)
    a(code("\n".join(pretty), "prolog", "engine/facts.pl (cuplikan, dibangkitkan otomatis)"))

    # ================================================================ IV
    a("<p>Gambar {{G:kg}} memperlihatkan cuplikan instance yang dihasilkan skrip pemuatan.</p>")
    a(figure(svg("kg.svg"), "Cuplikan instance di knowledge graph: disjungsi kategori Bakti BCA, hierarki wilayah, dan dua bentuk relasi antarbeasiswa", cls="landscape", key="kg"))
    a('<h1 id="IV">IV. Aturan dan Mekanisme Inferensi</h1>')
    a("<h2>IV.1 Logika tiga nilai</h2>")
    a("<p>Setiap syarat bernilai <span class='ok'>t</span> (terpenuhi), <span class='no'>f</span> (gagal), atau "
      "<span class='un'>u</span> (tidak diketahui). Konjungsi dan disjungsi mengikuti logika kuat tiga nilai Kleene (K3) [6]. "
      "Status beasiswa adalah konjungsi atas semua syarat wajib, ditambah syarat eksklusif implisit bila beasiswa punya "
      "pasangan eksklusif. Urutan prioritas pada proposal (gagal → tidak layak; tanpa gagal tetapi ada data kosong → belum "
      "dapat diputuskan; semua terpenuhi → layak) tepat sama dengan konjungsi K3. Syarat prioritas dan dokumen tidak ikut. "
      "Beasiswa tanpa satu pun syarat wajib yang dapat dievaluasi diberi status <i>perlu verifikasi manual</i> agar sistem "
      "tidak pernah menyatakan layak tanpa dasar.</p>")
    k3 = ('<div class="twocol"><div>' + table("Konjungsi K3 (dipakai untuk status dan isi cabang)", ["DAN", "t", "u", "f"], [
        ["<b>t</b>", "t", "u", "f"], ["<b>u</b>", "u", "u", "f"], ["<b>f</b>", "f", "f", "f"]], cls="k3") +
        '</div><div>' + table("Disjungsi K3 (dipakai untuk <code>salah_satu</code>)", ["ATAU", "t", "u", "f"], [
        ["<b>t</b>", "t", "t", "t"], ["<b>u</b>", "t", "u", "u"], ["<b>f</b>", "t", "u", "f"]], cls="k3") + "</div></div>")
    a(k3)
    a(figure(svg("flow.svg").replace('width="100%"', 'width="88%"', 1), "Alur inferensi untuk satu profil mahasiswa", key="flow"))
    a("<h2>IV.2 Aturan inti</h2>")
    a("<p>Rule base lengkap ada di Lampiran A. Tiga keputusan desain yang paling menentukan perilaku sistem:</p><ol>"
      "<li><b>Tanpa negation-as-failure atas data mahasiswa.</b> <code>nilai/3</code> gagal bila atribut tidak diketahui, "
      "lalu <code>eval/4</code> mengubah kegagalan itu menjadi <i>u</i>, bukan <i>f</i>. NAF hanya dipakai atas fakta KB yang "
      "memang tertutup (hierarki, daftar beasiswa).</li>"
      "<li><b>Tidak ada aturan khusus per beasiswa.</b> Tidak satu pun aturan menyebut nama beasiswa. Menambah beasiswa atau "
      "periode cukup menambah baris data; <code>periode_aktif/1</code> memilih syarat yang dievaluasi.</li>"
      "<li><b>Permintaan data minimal.</b> <code>data_kurang/3</code> hanya bekerja bila status belum dapat diputuskan, "
      "dan di dalam disjungsi hanya mengambil cabang yang masih <i>u</i>. Jika sudah ada syarat gagal, sistem tidak "
      "meminta data yang tidak akan mengubah keputusan.</li></ol>")
    a(code(between("engine/rules.pl", "nilai(P, A, V) :- memberchk", "usia_pada(P, date(Y,M,D), U) :-", include_end=False).rstrip()
           + "\n" + between("engine/rules.pl", "usia_pada(P, date(Y,M,D), U) :-", "( M < Ml ; M =:= Ml"),
           "prolog", "Nilai atribut: input, fakta lingkup, atau fakta turunan"))
    a(code(between("engine/rules.pl", "eval(ctx(P, B), c(Id, A, Op, V)", "k_atau(_, f)."), "prolog",
           "Evaluasi kondisi dengan logika Kleene"))
    a(code(between("engine/rules.pl", "status(P, B, Status) :- status", "status_dari(u, belum_dapat_diputuskan).")
           + "\n\n" + between("engine/rules.pl", "konflik(A, B, eksplisit)", "memberchk(SD, Dana), B \\== A."), "prolog",
           "Status kelayakan dan empat sumber konflik antarbeasiswa"))
    a("<h2>IV.3 Competency question</h2>")
    a(table("Competency question, predikat, dan contoh hasil", ["CQ", "Predikat", "Penalaran", "Contoh hasil (dari bagian VI)"], key="cq", rows=[
        ["CQ1", "<code>cq1(P, Layak)</code>", "eligibility inference ke semua beasiswa", "S1 → [djarum_plus]"],
        ["CQ2", "<code>cq2(P, B, Status, Gagal)</code>", "rule checking + explanation", "S1, Bakti BCA → tidak_layak, gagal [BCA-06]"],
        ["CQ3", "<code>cq3(P, B, Kurang)</code>", "missing data detection (minimal)", "S3 proposal, Djarum → [aktif_organisasi, beasiswa_aktif, ipk]"],
        ["CQ4", "<code>cq4([A=V], Daftar)</code>", "evaluasi parsial: terbuka = tidak gagal; khusus vs umum", "prodi Teknik Telekomunikasi → khusus: ZTE, Jürgen Dormann, Synergy"],
        ["CQ5", "<code>cq5(P, Daftar)</code>", "exclusivity constraint (4 sumber)", "S4 (KIP-K) → 15 beasiswa bentrok"],
        ["CQ6", "<code>cq6(P, Perubahan)</code>", "hypothetical (what-if)", "S1 semester 5 → Djarum layak→tidak, Cendekia BAZNAS tidak→layak"],
        ["CQ7", "<code>cq7(B, Atribut, Bukti)</code>", "provenance tracing", "Bakti BCA, usia → BCA-03 ← Buku Saku, entri Bakti BCA"],
    ], widths=["7%", "26%", "30%", "37%"]))
    a("<h2>IV.4 Uji unit aturan</h2>")
    a(table("Uji unit rule engine (plunit) — 26 uji, semua lulus", ["Unit", "Jml", "Yang diperiksa"], [
        ["kleene", "2", "tabel konjungsi dan disjungsi K3"],
        ["batas_nilai", "4", "IPK 3,00 vs 2,99; semester 3 vs 4; SKS 40 vs 41 (operator <code>gt</code> ketat)"],
        ["tiga_nilai", "4", "data kosong → belum dapat diputuskan; <i>f</i> mengalahkan <i>u</i>; tidak meminta data bila sudah gagal; prioritas tidak memengaruhi status"],
        ["turunan", "5", "usia per tanggal acuan (termasuk hari ulang tahun); usia tanpa tanggal lahir → tidak diketahui; hierarki wilayah dan prodi; skala ordinal"],
        ["disjungsi", "4", "satu cabang terpenuhi; sebagian diketahui → <i>u</i>; semua gagal → <i>f</i>; kategori Bakti BCA"],
        ["eksklusivitas", "4", "simetri; sumber dana APBN; mensyaratkan KIP-K; beasiswa sendiri tidak dihitung (perpanjangan)"],
        ["konsistensi", "3", "hasil sama untuk urutan input berbeda; syarat periode lain diabaikan; status manual bila tak ada syarat terevaluasi"],
    ], ["17%", "6%", "77%"]))

    # ================================================================ V
    a('<h1 id="V">V. Implementasi Sistem</h1>')
    a("<p>Gambar {{G:arch}} menunjukkan arsitektur akhir. Bentuknya sama dengan arsitektur hybrid pada proposal: "
      "<i>knowledge layer</i> diperbarui per periode, <i>reasoning layer</i> berjalan per permintaan, dan keduanya hanya "
      "bertemu di <code>engine/facts.pl</code>. Kotak Pengujian merangkum tiga jenis uji otomatis yang dijalankan.</p>")
    a(figure(svg("arch.svg").replace('width="100%"', 'width="86%"', 1), "Arsitektur implementasi ScholarMatch ITS", key="arch"))
    a("<h2>V.1 Struktur repositori</h2>")
    a(code("""scholarmatch-its/
├─ data/          providers, scholarships, requirements, sources, attributes,
│                 hierarchy, scales, exclusivity (.csv) — satu sumber kebenaran
├─ ontology/      scholarmatch.ttl (TBox), build_and_reason.py, negative_tests.py
├─ kb/            kbdata.py (validasi + penulis fakta), neo4j_io.py, schema.cypher
├─ engine/        rules.pl, cq.pl, scenarios.pl, tests.pl, demo.pl, facts.pl (hasil ekspor)
├─ app/           bridge.py (PySwip), server.py (Flask), templates/index.html
├─ tests/         test_cypher_roundtrip.py
└─ README.md, requirements.txt""", "text"))
    a("<h2>V.2 Alur data dan pembaruan periode</h2>")
    a("<p class='l'>Jalur utama: <code>data/*.csv</code> → <code>validate()</code> → <code>kb.neo4j_io load</code> (skema + MERGE) → "
      "<code>kb.neo4j_io export</code> → <code>engine/facts.pl</code>. Jalur pengembangan <code>kb.export_facts</code> "
      "menulis <code>facts.pl</code> langsung dari CSV dan dipakai oleh uji otomatis. Untuk periode baru, tim cukup menambah "
      "baris syarat bertanda periode itu lalu mengekspor dengan <code>--periode</code>, yang menulis <code>periode_aktif/1</code>; "
      "rule base tidak disentuh. "
      "Uji <code>periode_lain_diabaikan</code> memastikan syarat periode lain tidak ikut dievaluasi.</p>")
    a("<h2>V.3 Backend Python</h2>")
    a("<ul><li><b>Bridge.</b> <code>app/bridge.py</code> memuat <code>main.pl</code> sekali, lalu memanggil "
      "<code>laporan_json/2</code>. Profil dikirim sebagai JSON dan diurai di Prolog berdasarkan tipe atribut di KB, sehingga "
      "input pengguna tidak pernah disisipkan sebagai potongan kode Prolog. Nilai di luar kosakata (mis. departemen yang tidak "
      "dikenal) diperlakukan sebagai belum diisi.</li>"
      "<li><b>Thread-safety.</b> PySwip tidak thread-safe [12], sehingga semua kueri lewat satu <i>lock</i> dan Flask dijalankan "
      "dengan <code>threaded=False</code>. Untuk deployment, gunakan worker sinkron berbasis proses (satu proses, satu engine).</li>"
      "<li><b>Kinerja.</b> Satu laporan lengkap (17 beasiswa, jejak, data kurang, dan what-if) membutuhkan median 4,2 ms "
      "(p95 5,5 ms; 300 panggilan) di lingkungan pengembangan. Dua panggilan dengan profil sama menghasilkan JSON identik.</li></ul>")
    a("<h2>V.4 Antarmuka web</h2>")
    a("<p>Framework yang ditetapkan adalah Flask dengan template server-side. Formulir dibangkitkan dari kosakata atribut "
      "di KB (27 isian dalam kelompok Akademik, Administratif, Ekonomi), sehingga atribut baru otomatis muncul. Kotak "
      "\"Tidak menerima beasiswa\" membedakan daftar kosong (<code>[]</code>) dari daftar yang belum diisi. Halaman hasil "
      "menampilkan ringkasan status, data yang paling banyak membuka status <i>belum dapat diputuskan</i>, perubahan status "
      "semester depan, dan kartu per beasiswa berisi jejak syarat beserta tautan sumbernya (Gambar {{G:ui}}).</p>")
    a(figure('<img src="../img/ui_results.png">',
             "Panel hasil antarmuka web untuk profil S5: ringkasan status, data berpengaruh, what-if, dan jejak Bakti BCA",
             cls="shot", key="ui"))

    # ================================================================ VI
    a('<h1 id="VI">VI. Demonstrasi Inferensi</h1>')
    a("<p>Kelima skenario dijalankan dengan <code>swipl engine/demo.pl</code> pada tanggal evaluasi yang dibekukan "
      "(7 Desember 2026) agar usia turunan dapat direproduksi. Seluruh 17 beasiswa dievaluasi pada setiap skenario; Tabel {{T:skenario}} "
      "membandingkan kesimpulan yang diharapkan di proposal dengan keluaran sistem. Ini demonstrasi penalaran, bukan evaluasi "
      "akurasi; evaluasi terhadap ground truth dilakukan pada tahap berikutnya.</p>")
    a(table("Kesimpulan yang diharapkan (proposal) dan keluaran sistem",
            ["Skenario", "Data", "Diharapkan", "Keluaran sistem"], key="skenario", rows=[
        ["S1", "sem 4, IPK 3,40, Informatika, aktif organisasi, tanpa beasiswa",
         "Djarum layak; BI Unggulan tidak layak (IPK &lt; 3,50); Bakti BCA tidak layak (semester ≠ 3)",
         "<span class='ok'>sesuai</span>. Total: 1 layak, 8 belum, 8 tidak layak. BI Reguler belum dapat diputuskan (SKS, tanggal lahir)."],
        ["S2", "sem 5, IPK 3,30, Informatika, tanpa beasiswa",
         "Cendekia BAZNAS layak; ZTE tidak layak (departemen)",
         "<span class='ok'>sesuai</span>. ZTE gagal di ZTE-01; ZTE-03 (nilai terendah) masih <i>u</i> tetapi tidak relevan."],
        ["S3", "sem 4, IPK kosong",
         "Djarum belum dapat diputuskan; sistem meminta IPK",
         "<span class='un'>berbeda sebagian</span>: dengan data persis seperti proposal, sistem meminta IPK, keaktifan organisasi, "
         "dan beasiswa aktif. Setelah dua data terakhir dilengkapi, hanya IPK yang diminta."],
        ["S4", "sem 4, IPK 3,20, aktif organisasi, menerima KIP-K",
         "Djarum tidak layak; satu-satunya syarat gagal: beasiswa lain",
         "<span class='ok'>sesuai</span> (hanya DBP-05 gagal). Tambahan: KJMU gagal karena sumber dana APBN, Pemuda Tangguh karena <i>exclusiveWith</i>."],
        ["S5 (baru)", "sem 3, IPK 3,30, Teknik Elektro, Kab. Kutai Timur, lahir 10-03-2005, sertifikat akademik",
         "Kaltim Tuntas layak lewat hierarki; Bakti BCA layak lewat kategori akademik dan usia turunan",
         "<span class='ok'>sesuai</span>. 4 layak (Bakti BCA, Synergy, Kaltim Tuntas, Tuntas Kutai Timur); Jürgen Dormann gagal (IPK &lt; 3,40)."],
    ], widths=["10%", "25%", "29%", "36%"]))
    demo = read("docs/out/demo.txt")

    def block(start, end_marker):
        lines = demo.splitlines()
        i = next(k for k, l in enumerate(lines) if l.startswith(start))
        j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith(end_marker)), len(lines))
        return "\n".join(l for l in lines[i + 1:j] if l.strip())

    a("<p><b>S4: tiga bentuk konflik.</b> Djarum gagal karena syaratnya sendiri, Pemuda Tangguh karena relasi "
      "<i>exclusiveWith</i> yang disimpan, dan KJMU karena aturan sumber dana. Perhatikan bahwa domisili Pemuda Tangguh dan KJMU "
      "masih <i>u</i>, tetapi status tetap <i>tidak layak</i> karena <i>f</i> mendominasi.</p>")
    a(code(block("-- s4 / djarum_plus", "-- s4 / pemuda") + "\n\n" + block("-- s4 / pemuda_tangguh", "-- s4 / kjmu")
           + "\n\n" + block("-- s4 / kjmu", "-- s5 / bakti"), "text", "swipl engine/demo.pl — S4"))
    a("<p><b>S5: disjungsi, usia turunan, dan hierarki.</b> Cabang <i>akademik</i> terpenuhi sehingga grup kategori bernilai "
      "<i>t</i> walaupun dua cabang lain masih <i>u</i>; usia dihitung per 31 Desember 2025 dari tanggal lahir; domisili "
      "Kab. Kutai Timur memenuhi syarat \"Kalimantan Timur\" lewat <code>bagian_dari*</code>.</p>")
    a(code(block("-- s5 / bakti_bca", "-- s5 / tuntas") + "\n\n" + block("-- s5 / tuntas_kaltim", "-- s5 / jurgen"),
           "text", "swipl engine/demo.pl — S5"))
    a("<p><b>S3: permintaan data.</b> Dengan profil persis seperti proposal, tiga data diminta. Setelah keaktifan organisasi "
      "dan beasiswa aktif diisi, hanya IPK yang diminta, sesuai maksud skenario.</p>")
    a(code(block("-- s3_proposal / djarum_plus", "-- s3 / djarum") + "\n\n" + block("-- s3 / djarum_plus", "-- s4 / djarum"),
           "text", "swipl engine/demo.pl — S3"))
    dl = demo.splitlines()
    cq = "\n".join(dl[next(k for k, l in enumerate(dl) if l.startswith("CQ1")):])
    a(code(cq, "text", "swipl engine/demo.pl — keluaran CQ1–CQ7"))
    a("<p>Pada CQ5, 13 dari 15 konflik berasal dari syarat \"tidak menerima beasiswa lain\" di beasiswa tujuan; hanya dua yang "
      "butuh pengetahuan tambahan (sumber dana dan relasi eksplisit). Pada CQ6, Djarum berubah menjadi tidak layak di semester 5, "
      "sedangkan Cendekia BAZNAS menjadi layak. Asumsinya: syarat periode berikutnya sama dengan periode aktif.</p>")

    # ================================================================ VII
    a('<h1 id="VII">VII. Rencana Tahap Test &amp; Evaluate</h1>')
    a("<ol>"
      "<li><b>Lengkapi KB.</b> Migrasikan sisa beasiswa hasil akuisisi ke format CSV yang sama, lalu jalankan "
      "<code>validate()</code>. Sebagian besar pola di Buku Saku cukup diwakili operator yang ada dengan menambah atribut ke "
      "kosakata; pola yang benar-benar baru ditambah sebagai klausa <code>cek/5</code> tanpa mengubah aturan lain.</li>"
      "<li><b>Jalankan jalur Neo4j penuh</b> pada server tim (<code>load</code> lalu <code>export</code>) dan bandingkan "
      "<code>facts.pl</code> hasilnya dengan jalur CSV menggunakan uji round-trip yang sama.</li>"
      "<li><b>Test case ground truth.</b> Dua belas kasus sesuai komposisi proposal (4 layak, 4 tidak layak termasuk nilai batas, "
      "2 data belum tersedia, 2 konflik), ditambah kasus untuk pola baru: hierarki wilayah/prodi, disjungsi, usia per tanggal "
      "acuan, sumber dana, dan syarat prioritas.</li>"
      "<li><b>Metrik.</b> Akurasi status terhadap ground truth, ketepatan jejak (syarat gagal dan sumber yang ditampilkan), dan "
      "konsistensi (profil setara dan urutan input berbeda menghasilkan status sama).</li>"
      "<li><b>Keterbatasan yang dicatat.</b> Edisi Buku Saku yang dipakai masih merujuk tahun 2025 (mis. usia per 31 Desember "
      "2025), sehingga periode 2027 perlu baris baru. Data seperti SKTM dan DTKS dinilai dari pengakuan pengguna; sistem tidak "
      "memverifikasi dokumen. Frasa \"beasiswa sejenis\" pada Pemuda Tangguh ditafsirkan sebagai daftar eksplisit (KIP, PIP) "
      "dan perlu dikonfirmasi ke Ditmawa.</li></ol>")

    # ================================================================ REF
    a('<h1 id="REF">Referensi</h1><div class="ref">')
    refs = [
        "Direktorat Kemahasiswaan ITS. <i>Buku Saku Beasiswa ITS</i>. https://www.its.ac.id/telektro/wp-content/uploads/sites/27/2026/11/Buku-Saku-Beasiswa-ITS.pdf (diakses 7 Desember 2026).",
        "Kompas TV. \"Djarum Beasiswa Plus 2026/2027 Resmi Dibuka, Cek Syarat dan Jadwal Pendaftarannya\", 9 April 2026. https://www.kompas.tv/pendidikan/661858/djarum-beasiswa-plus-2026-2027-resmi-dibuka-cek-syarat-dan-jadwal-pendaftarannya",
        "Departemen Matematika ITS. Informasi Djarum Beasiswa Plus (periode sebelumnya). https://www.its.ac.id/matematika/?p=5934",
        "Departemen Teknik Elektro ITS. S1 – Teknik Telekomunikasi. https://www.its.ac.id/telektro/akademik/prodi-telekomunikasi/",
        "Neo4j. <i>Cypher Manual 5: Constraints</i>. https://neo4j.com/docs/cypher-manual/5/constraints/",
        "Kleene, S. C. (1952). <i>Introduction to Metamathematics</i>. North-Holland.",
        "Reiter, R. (1978). On Closed World Data Bases. Dalam H. Gallaire &amp; J. Minker (Ed.), <i>Logic and Data Bases</i> (hlm. 55–76). Plenum Press.",
        "W3C. (2012). <i>OWL 2 Web Ontology Language: Structural Specification and Functional-Style Syntax</i> (2nd ed.). https://www.w3.org/TR/owl2-syntax/",
        "Glimm, B., Horrocks, I., Motik, B., Stoilos, G., &amp; Wang, Z. (2014). HermiT: An OWL 2 Reasoner. <i>Journal of Automated Reasoning</i>, 53(3), 245–269.",
        "Lamy, J.-B. (2017). Owlready: Ontology-oriented programming in Python with automatic classification and high level constructs for biomedical ontologies. <i>Artificial Intelligence in Medicine</i>, 80, 11–28.",
        "SWI-Prolog Reference Manual dan dokumentasi plunit. https://www.swi-prolog.org/",
        "PySwip: Python–SWI-Prolog bridge. https://github.com/yuce/pyswip (catatan thread-safety: issue #3).",
        "Hidayati, S. C. <i>EF234505 Rekayasa Sistem Berbasis Pengetahuan: Instruksi Proyek Akhir</i>. Departemen Teknik Informatika ITS.",
        "Taqy, R. A. F., Akmal, M. H., Fernanda, A. P., &amp; Kumarkono, J. <i>Proposal Final Project RSBP (C): ScholarMatch ITS</i>.",
    ]
    a("".join(f"<p>[{i}] {r}</p>" for i, r in enumerate(refs, 1)) + "</div>")

    # ================================================================ LAMPIRAN
    a('<h1 id="LA">Lampiran A. Rule base lengkap (engine/rules.pl)</h1>')
    a(code(read("engine/rules.pl"), "prolog", cls="long"))
    a('<h1 id="LB">Lampiran B. Keluaran pengujian</h1>')
    a(code((DOC / "out" / "plunit.txt").read_text().strip(), "text", "swipl -g run_tests -t halt engine/tests.pl"))
    a(code((ROOT / "ontology" / "reasoning-report.txt").read_text().strip(), "text", "python -m ontology.build_and_reason"))
    a(code((ROOT / "ontology" / "negative-tests.txt").read_text().strip(), "text", "python -m ontology.negative_tests"))
    a(code((DOC / "out" / "roundtrip.txt").read_text().strip(), "text", "python -m tests.test_cypher_roundtrip"))
    a(code((DOC / "out" / "bench.txt").read_text().strip(), "text", "benchmark bridge (300 panggilan)"))

    doc = ('<!doctype html><html lang="id"><head><meta charset="utf-8"><title>ScholarMatch ITS — Model &amp; Build</title>'
           f"<style>{CSS}</style></head><body>" + "\n".join(P) + "</body></html>")

    def sub(m):
        return str(_keys[m.group(1)])
    doc = re.sub(r"\{\{([TG]:[a-z_]+)\}\}", sub, doc)
    assert "{{" not in doc, "placeholder tak terselesaikan"
    return doc


# ------------------------------------------------------------------ render
def render(html_path: Path, pdf_path: Path, footer: bool):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page()
        pg.goto(html_path.as_uri())
        pg.wait_for_timeout(600)
        kw = dict(path=str(pdf_path), format="A4", print_background=True, prefer_css_page_size=True)
        if footer:
            kw.update(display_header_footer=True, header_template="<span></span>",
                      footer_template=('<div style="width:100%;font-family:Poppins,sans-serif;font-size:7.5pt;color:#667;'
                                       'padding:0 21mm 0 23mm;display:flex;justify-content:space-between">'
                                       '<span>ScholarMatch ITS · Model &amp; Build</span>'
                                       '<span class="pageNumber"></span></div>'))
        pg.pdf(**kw)
        b.close()


def find_pages(pdf_path: Path, keys: dict[str, str]) -> dict[str, str]:
    import pdfplumber
    found = {}
    with pdfplumber.open(str(pdf_path)) as pdf:
        texts = [(i + 1, (pg.extract_text() or "")) for i, pg in enumerate(pdf.pages)]
    for k, needle in keys.items():
        for no, t in texts[1:] + texts[:1]:           # halaman 1 memuat daftar isi: diperiksa terakhir
            if any(line.strip().startswith(needle) for line in t.splitlines()):
                found[k] = str(no)
                break
    return found


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cover = COVER.replace("LOGO", (DOC / "img" / "its_logo.png").as_uri())
    (OUT / "cover.html").write_text(cover, encoding="utf-8")
    render(OUT / "cover.html", OUT / "cover.pdf", footer=False)

    heads = {"I": "I. Ringkasan dan Perubahan", "II": "II. Knowledge Acquisition", "III": "III. Representasi Pengetahuan",
             "III.1": "III.1 Ontologi OWL 2", "III.2": "III.2 Knowledge graph Neo4j", "III.3": "III.3 Syarat sebagai term",
             "IV": "IV. Aturan dan Mekanisme", "V": "V. Implementasi Sistem", "VI": "VI. Demonstrasi Inferensi",
             "VII": "VII. Rencana Tahap", "REF": "Referensi", "LA": "Lampiran A.", "LB": "Lampiran B."}
    pages: dict[str, str] = {}
    for _ in range(2):                                  # dua lintasan untuk nomor halaman daftar isi
        (OUT / "body.html").write_text(body(pages), encoding="utf-8")
        render(OUT / "body.html", OUT / "body.pdf", footer=True)
        pages = find_pages(OUT / "body.pdf", heads)
    print("halaman:", pages)

    from pypdf import PdfReader, PdfWriter
    w = PdfWriter()
    for f in ("cover.pdf", "body.pdf"):
        for pg in PdfReader(str(OUT / f)).pages:
            w.add_page(pg)
    w.add_metadata({"/Title": "ScholarMatch ITS — Model & Build Final Project RSBP (C)",
                    "/Author": "Reza Afzaal Faizullah Taqy, Muhammad Hilbran Akmal, Ary Pasya Fernanda, Jason Kumarkono",
                    "/Subject": "Rekayasa Sistem Berbasis Pengetahuan (C) — Tahap 02 Model & Build"})
    final = OUT / "Model_Build_Final_Project_RSBP_C.pdf"
    with open(final, "wb") as f:
        w.write(f)
    print("ditulis:", final, len(w.pages), "halaman")


if __name__ == "__main__":
    main()
