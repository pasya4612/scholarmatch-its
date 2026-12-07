"""Representasi tabular KB ScholarMatch ITS dan penulis fakta Prolog.

Satu struktur data (dict berisi list baris) dipakai bersama oleh dua jalur:
  - CSV  -> facts.pl      (pengembangan / pengujian tanpa server)
  - Neo4j -> facts.pl     (jalur utama, lihat kb/neo4j_io.py)
Karena kedua jalur menghasilkan baris berkolom sama, penulis fakta hanya satu.
"""
from __future__ import annotations

import csv
import re
from collections import OrderedDict
from datetime import date
from pathlib import Path

TABLES = ["providers", "scholarships", "sources", "attributes", "hierarchy",
          "scales", "requirements", "exclusivity"]

LIST_OPS = {"dalam", "tidak_dalam", "tanpa_sumber_dana"}
NUM_OPS = {"ge", "gt", "le", "lt"}
EQ_OPS = {"eq", "neq"}


# ----------------------------------------------------------------- input ---
def load_csv(data_dir: str | Path) -> dict[str, list[dict]]:
    data_dir = Path(data_dir)
    kb = {}
    for t in TABLES:
        with open(data_dir / f"{t}.csv", newline="", encoding="utf-8") as f:
            kb[t] = [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]
    return kb


def validate(kb: dict[str, list[dict]]) -> list[str]:
    """Pemeriksaan integritas yang tidak bisa dipaksakan oleh Neo4j Community
    (property existence constraint hanya ada di Enterprise)."""
    errs = []
    ids = {t: {r.get("id") for r in kb[t]} for t in ("providers", "scholarships", "sources", "attributes")}
    units = {r["id"] for r in kb["hierarchy"]}
    scales = {r["skala"] for r in kb["scales"]}
    seen = set()
    for r in kb["requirements"]:
        rid = r["id"]
        if rid in seen:
            errs.append(f"{rid}: id ganda")
        seen.add(rid)
        if r["beasiswa"] not in ids["scholarships"]:
            errs.append(f"{rid}: beasiswa '{r['beasiswa']}' tidak ada")
        if not r["sumber"]:
            errs.append(f"{rid}: tidak punya sumber (provenance wajib)")
        for s in r["sumber"].split("|"):
            if s and s not in ids["sources"]:
                errs.append(f"{rid}: sumber '{s}' tidak ada")
        if r["jenis"] == "dokumen":
            continue
        if r["atribut"] not in ids["attributes"]:
            errs.append(f"{rid}: atribut '{r['atribut']}' tidak ada di kosakata")
        hier_attr = {a["id"] for a in kb["attributes"] if a["tipe"] in ("wilayah", "unit_akademik")}
        if r["operator"] in ("dalam", "tidak_dalam") and r["atribut"] in hier_attr:
            for v in r["nilai"].split("|"):
                if v not in units:
                    errs.append(f"{rid}: nilai '{v}' tidak ada di hierarki")
        if r["operator"] in NUM_OPS and r["param"] and not _is_date(r["param"]) and r["param"] not in scales:
            errs.append(f"{rid}: skala '{r['param']}' tidak ada")
        if bool(r["grup"]) != bool(r["cabang"]):
            errs.append(f"{rid}: grup dan cabang harus diisi bersamaan")
    for r in kb["scholarships"]:
        if r["penyedia"] not in ids["providers"]:
            errs.append(f"{r['id']}: penyedia '{r['penyedia']}' tidak ada")
    for r in kb["exclusivity"]:
        for k in ("beasiswa_a", "beasiswa_b"):
            if r[k] not in ids["scholarships"]:
                errs.append(f"eksklusif: '{r[k]}' tidak ada")
    return errs


# ------------------------------------------------------- prolog encoding ---
_ATOM_RE = re.compile(r"^[a-z][a-zA-Z0-9_]*$")


def atom(s: str) -> str:
    s = str(s)
    if _ATOM_RE.match(s):
        return s
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def _is_num(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def _is_date(s: str) -> bool:
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", s or ""))


def num(s: str) -> str:
    f = float(s)
    return str(int(f)) if f.is_integer() and "." not in s else repr(f)


def date_term(s: str) -> str:
    d = date.fromisoformat(s)
    return f"date({d.year},{d.month},{d.day})"


def scalar(s: str) -> str:
    return num(s) if _is_num(s) else atom(s)


def attr_term(r: dict) -> str:
    if r["atribut"] == "usia" and _is_date(r["param"]):
        return f"usia_pada({date_term(r['param'])})"
    return atom(r["atribut"])


def value_term(r: dict) -> str:
    op, v, p = r["operator"], r["nilai"], r["param"]
    if op in LIST_OPS:
        return "[" + ",".join(atom(x) for x in v.split("|")) + "]"
    if op == "antara":
        lo, hi = v.split("|")
        return f"[{num(lo)},{num(hi)}]"
    if op == "kosong":
        return "[]"
    if op == "memuat":
        return atom(v)
    if op in NUM_OPS:
        if p and not _is_date(p):                      # skala ordinal
            return f"ord({atom(p)},{atom(v)})"
        return num(v)
    if op in EQ_OPS:
        return scalar(v)
    raise ValueError(f"operator tidak dikenal: {op} ({r['id']})")


def cond_term(r: dict) -> str:
    return f"c({atom(r['id'])},{attr_term(r)},{r['operator']},{value_term(r)})"


# ------------------------------------------------------------ fact writer ---
def build_facts(kb: dict[str, list[dict]], origin: str, period: int = 2026) -> str:
    out = [":- encoding(utf8).",
           f"% facts.pl — DIBANGKITKAN OTOMATIS dari {origin}. Jangan disunting manual.",
           "% Ubah data di sumber (CSV/Neo4j), lalu jalankan: python -m kb.export_facts",
           ":- discontiguous syarat/6, teks_syarat/2, sumber_syarat/3, dokumen/4.",
           ":- dynamic beasiswa/6, syarat/6, dokumen/4, eksklusif_dengan/3.", "",
           f"periode_aktif({period}).", ""]

    out.append("% penyedia(Id, Nama, Jenis).")
    out += [f"penyedia({atom(r['id'])},{atom(r['nama'])},{atom(r['jenis'])})." for r in kb["providers"]]
    out.append("\n% beasiswa(Id, Nama, Penyedia, SumberDana, IkatanDinas, Periode).")
    out += [f"beasiswa({atom(r['id'])},{atom(r['nama'])},{atom(r['penyedia'])},{atom(r['sumber_dana'])},"
            f"{atom(r['ikatan_dinas'])},{num(r['periode'])})." for r in kb["scholarships"]]

    out.append("\n% sumber(Id, Judul, Penerbit, Url, TanggalAkses, Jenis).")
    out += [f"sumber({atom(r['id'])},{atom(r['judul'])},{atom(r['penerbit'])},{atom(r['url'])},"
            f"{date_term(r['diakses'])},{atom(r['jenis'])})." for r in kb["sources"]]

    out.append("\n% atribut(Id, Label, Tipe, Kategori, Pertanyaan).")
    out += [f"atribut({atom(r['id'])},{atom(r['label'])},{atom(r['tipe'])},{atom(r['kategori'])},"
            f"{atom(r['pertanyaan'])})." for r in kb["attributes"]]

    out.append("\n% entitas(Id, Label, Jenis).  bagian_dari(Anak, Induk).")
    out += [f"entitas({atom(r['id'])},{atom(r['label'])},{atom(r['jenis'])})." for r in kb["hierarchy"]]
    out += [f"bagian_dari({atom(r['id'])},{atom(r['induk'])})." for r in kb["hierarchy"] if r["induk"]]

    out.append("\n% skala(Skala, Nilai, Peringkat).")
    out += [f"skala({atom(r['skala'])},{atom(r['nilai'])},{num(r['peringkat'])})." for r in kb["scales"]]

    out.append("\n% eksklusif_dengan(A, B, Alasan).  sumber_eksklusif(A, B, Sumber, Lokasi).")
    for r in kb["exclusivity"]:
        out.append(f"eksklusif_dengan({atom(r['beasiswa_a'])},{atom(r['beasiswa_b'])},{atom(r['alasan'])}).")
        out.append(f"sumber_eksklusif({atom(r['beasiswa_a'])},{atom(r['beasiswa_b'])},{atom(r['sumber'])},{atom(r['lokasi'])}).")

    out.append("\n% syarat(Id, Beasiswa, Periode, Jenis, Kategori, Kondisi).")
    out.append("% Kondisi: c(Id,Atribut,Operator,Nilai) | salah_satu([cabang(Label, semua([c(...),...])),...])")
    reqs = sorted(kb["requirements"], key=lambda r: (r["beasiswa"], r["id"]))
    groups: "OrderedDict[tuple, OrderedDict[str, list]]" = OrderedDict()
    for r in reqs:
        per = num(r["periode"])
        if r["jenis"] == "dokumen":
            out.append(f"dokumen({atom(r['id'])},{atom(r['beasiswa'])},{per},{atom(r['teks'])}).")
        elif not r["grup"]:
            out.append(f"syarat({atom(r['id'])},{atom(r['beasiswa'])},{per},{r['jenis']},"
                       f"{atom(r['kategori'])},{cond_term(r)}).")
        else:
            groups.setdefault((r["beasiswa"], r["grup"]), OrderedDict()).setdefault(r["cabang"], []).append(r)
        out.append(f"teks_syarat({atom(r['id'])},{atom(r['teks'])}).")
        for s in r["sumber"].split("|"):
            out.append(f"sumber_syarat({atom(r['id'])},{atom(s)},{atom(r['lokasi'])}).")
    for (b, g), branches in groups.items():
        first = next(iter(branches.values()))[0]
        cats = {r["kategori"] for rows in branches.values() for r in rows}
        cat = cats.pop() if len(cats) == 1 else "campuran"
        alts = ",".join(f"cabang({atom(lbl)},semua([{','.join(cond_term(r) for r in rows)}]))"
                        for lbl, rows in branches.items())
        out.append(f"syarat({atom(g)},{atom(b)},{num(first['periode'])},{first['jenis']},{atom(cat)},"
                   f"salah_satu([{alts}])).")
        out.append(f"teks_syarat({atom(g)},{atom('Memenuhi salah satu: ' + ' / '.join(branches))}).")
        srcs = OrderedDict((s, first["lokasi"]) for rows in branches.values() for r in rows
                           for s in r["sumber"].split("|"))
        out += [f"sumber_syarat({atom(g)},{atom(s)},{atom(l)})." for s, l in srcs.items()]
    return "\n".join(out) + "\n"


def stats(kb: dict[str, list[dict]]) -> dict[str, int]:
    reqs = kb["requirements"]
    return {
        "beasiswa": len(kb["scholarships"]),
        "penyedia": len(kb["providers"]),
        "syarat_atomik_dievaluasi": sum(r["jenis"] != "dokumen" for r in reqs),
        "syarat_dokumen": sum(r["jenis"] == "dokumen" for r in reqs),
        "grup_disjungtif": len({(r["beasiswa"], r["grup"]) for r in reqs if r["grup"]}),
        "sumber": len(kb["sources"]),
        "atribut": len(kb["attributes"]),
        "entitas_hierarki": len(kb["hierarchy"]),
        "relasi_eksklusif": len(kb["exclusivity"]),
    }
