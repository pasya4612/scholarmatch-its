"""Jembatan Python <-> SWI-Prolog (PySwip).

PySwip tidak thread-safe, jadi seluruh pemanggilan Prolog dilewatkan melalui
satu kunci dan server dijalankan single-threaded (lihat app/server.py).
Profil dikirim sebagai JSON dan diurai oleh Prolog (laporan_json/2), sehingga
tidak ada string input pengguna yang disisipkan langsung ke dalam kueri.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path

from pyswip import Prolog

ENGINE = Path(__file__).resolve().parents[1] / "engine"


class Engine:
    def __init__(self, main_file: Path = ENGINE / "main.pl"):
        self._lock = threading.Lock()
        self._pl = Prolog()
        self._pl.consult(str(main_file))

    @staticmethod
    def _quote(s: str) -> str:
        return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"

    def _one(self, query: str) -> dict | None:
        with self._lock:
            res = list(self._pl.query(query, maxresult=1))
        return res[0] if res else None

    def laporan(self, profil: dict) -> dict:
        """Status, jejak, data kurang, dan what-if untuk semua beasiswa."""
        js = json.dumps(profil, ensure_ascii=True)
        r = self._one(f"laporan_json({self._quote(js)}, Out)")
        if r is None:
            raise ValueError("Profil tidak dapat dievaluasi")
        out = r["Out"]
        return json.loads(out.decode() if isinstance(out, bytes) else out)

    def opsi(self) -> dict:
        """Daftar pilihan untuk formulir, diambil dari KB (bukan di-hardcode)."""
        def rows(q, keys):
            with self._lock:
                return [{k: _s(r[k]) for k in keys} for r in self._pl.query(q)]
        return {
            "departemen": rows("entitas(Id, Label, J), memberchk(J, [departemen, prodi])", ["Id", "Label"]),
            "domisili": rows("entitas(Id, Label, J), memberchk(J, [kota, kabupaten])", ["Id", "Label"]),
            "beasiswa": rows("beasiswa(Id, Label, _, _, _, _)", ["Id", "Label"]),
            "atribut": rows("atribut(Id, Label, Tipe, Kat, Q), Tipe \\== lingkup, Tipe \\== turunan",
                            ["Id", "Label", "Tipe", "Kat", "Q"]),
            "skala": rows("skala(S, V, R)", ["S", "V", "R"]),
        }


def _s(v):
    return v.decode() if isinstance(v, bytes) else (str(v) if not isinstance(v, (int, float)) else v)
