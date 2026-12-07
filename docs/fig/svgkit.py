"""Helper kecil untuk diagram SVG bergaya seragam (dipakai oleh gambar laporan)."""
from html import escape

FONT = "Poppins, 'DejaVu Sans', sans-serif"
INK = "#2f3e4e"


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []

    def add(self, s):
        self.parts.append(s)

    def box(self, x, y, w, title, lines=(), head="#e8ecf0", border="#7a8794", dashed=False,
            sub=None, title_size=11, line_size=9.2, line_h=14, align="left", fill="white"):
        h = 24 + len(lines) * line_h + (10 if lines else 0)
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{border}" stroke-width="1.3"{dash}/>')
        self.add(f'<path d="M{x+0.65},{y+24} V{y+5} a4.35,4.35 0 0 1 4.35,-4.35 H{x+w-5} a4.35,4.35 0 0 1 4.35,4.35 V{y+24} Z" fill="{head}"/>')
        if lines:
            self.add(f'<line x1="{x}" y1="{y+24}" x2="{x+w}" y2="{y+24}" stroke="{border}" stroke-width="0.8"/>')
        t = f'<tspan font-weight="700">{escape(title)}</tspan>'
        if sub:
            t += f'<tspan font-size="8.5" fill="#5b6b7c"> {escape(sub)}</tspan>'
        self.add(f'<text x="{x+w/2}" y="{y+16.5}" text-anchor="middle" font-size="{title_size}" fill="{INK}">{t}</text>')
        for i, ln in enumerate(lines):
            tx = x + 8 if align == "left" else x + w / 2
            anchor = "start" if align == "left" else "middle"
            self.add(f'<text x="{tx}" y="{y+24+15+i*line_h}" text-anchor="{anchor}" font-size="{line_size}" fill="{INK}">{escape(ln)}</text>')
        return (x, y, w, h)

    def pill(self, x, y, w, h, text, fill, stroke, size=9.5, bold=False, color=INK):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        fw = ' font-weight="700"' if bold else ""
        self.add(f'<text x="{x+w/2}" y="{y+h/2+3.4}" text-anchor="middle" font-size="{size}"{fw} fill="{color}">{escape(text)}</text>')

    def rect(self, x, y, w, h, fill, stroke="none", rx=6, dashed=False, sw=1.2):
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')

    def text(self, x, y, s, size=9, anchor="middle", color=INK, bold=False, italic=False):
        fw = ' font-weight="700"' if bold else ""
        fs = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}"{fw}{fs}>{escape(s)}</text>')

    def path(self, d, color=INK, dashed=False, marker="arrow", width=1.2):
        dash = ' stroke-dasharray="6 4"' if dashed else ""
        mk = f' marker-end="url(#{marker})"' if marker else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dash}{mk}/>')

    def render(self):
        defs = f'''<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
<marker id="arrow_or" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#d9731f"/></marker>
<marker id="arrow_gr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#8a96a3"/></marker>
<marker id="tri" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="white" stroke="#4c9a52" stroke-width="1.3"/></marker>
</defs>'''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="{FONT}" width="{self.w}" height="{self.h}">{defs}' + "".join(self.parts) + "</svg>")
