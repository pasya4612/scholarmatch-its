"""Antarmuka web ScholarMatch ITS (Flask).

Jalankan:  python -m app.server   lalu buka http://127.0.0.1:5000
Server sengaja single-threaded (threaded=False) karena PySwip tidak thread-safe;
untuk produksi gunakan gunicorn dengan worker sinkron (satu proses = satu engine).
"""
from __future__ import annotations

import re
from datetime import date

from flask import Flask, render_template, request

from app.bridge import Engine

app = Flask(__name__)
engine = Engine()
OPSI = engine.opsi()
ATRIBUT = OPSI["atribut"]
KATEGORI = [("akademik", "Akademik"), ("administratif", "Administratif"), ("ekonomi", "Ekonomi")]
STATUS_URUT = ["layak", "belum_dapat_diputuskan", "tidak_layak", "perlu_verifikasi_manual"]
STATUS_LABEL = {"layak": "Layak", "belum_dapat_diputuskan": "Belum dapat diputuskan",
                "tidak_layak": "Tidak layak", "perlu_verifikasi_manual": "Perlu verifikasi manual"}


def profil_dari_form(form) -> dict:
    """Validasi dan konversi tipe sesuai kosakata atribut di KB."""
    p: dict = {"tanggal_evaluasi": form.get("tanggal_evaluasi") or date.today().isoformat()}
    for a in ATRIBUT:
        k, tipe = a["Id"], a["Tipe"]
        if tipe == "daftar_beasiswa":
            if form.get("tanpa_beasiswa"):
                p[k] = []
            elif form.getlist(k):
                p[k] = form.getlist(k)
            continue
        v = (form.get(k) or "").strip().replace(",", ".")
        if not v:
            continue
        try:
            if tipe == "angka":
                p[k] = float(v)
            elif tipe == "bulat":
                p[k] = int(v)
            elif tipe == "boolean":
                p[k] = {"true": True, "false": False}[v]
            elif tipe == "tanggal":
                p[k] = date.fromisoformat(v).isoformat()
            elif re.fullmatch(r"[a-z0-9_]+", v):
                p[k] = v
        except (ValueError, KeyError):
            pass                       # input tak valid diperlakukan sebagai "belum diisi"
    return p


@app.route("/", methods=["GET", "POST"])
def index():
    hasil, profil = None, {}
    if request.method == "POST":
        profil = profil_dari_form(request.form)
        hasil = engine.laporan(profil)
        hasil["beasiswa"].sort(key=lambda b: (STATUS_URUT.index(b["status"]), b["nama"]))
    return render_template("index.html", opsi=OPSI, atribut=ATRIBUT, kategori=KATEGORI,
                           form=request.form, hasil=hasil, label=STATUS_LABEL)


if __name__ == "__main__":
    app.run(debug=False, threaded=False)
