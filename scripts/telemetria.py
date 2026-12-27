"""Dibuja el panel de actividad del README con datos reales de GitHub.

Lee los archivos que genera cada día la acción "Refresh profile dashboard" en
assets/generated (estadísticas, rachas, lenguajes y calendario) y escribe
telemetria.svg y telemetria-movil.svg. Si alguno cambia de formato, falla y el
panel anterior se conserva.
"""
import datetime, html, re
from galeria import *

GEN = RAIZ / "assets" / "generated"
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()

def leer():
    st = (GEN / "github-stats.svg").read_text(encoding="utf-8"); d = {}
    for k in ("stars", "commits", "prs", "issues", "contribs"):
        m = re.search(rf'data-testid="{k}"[^>]*>\s*([^<]+?)\s*<', st)
        if not m: raise SystemExit(f"Falta {k} en github-stats.svg")
        d[k] = m.group(1)
    tx = [html.unescape(t).strip() for t in re.findall(r"<text[^>]*>\s*([^<]*?)\s*</text>", (GEN / "contribution-streak.svg").read_text(encoding="utf-8"))]
    if len(tx) != 9 or tx[1] != "Contribuciones Totales" or tx[3] != "Racha Actual" or tx[7] != "Racha Más Larga":
        raise SystemExit(f"Formato inesperado en contribution-streak.svg: {tx}")
    d.update(total=tx[0], desde=tx[2].split(" - ")[0], actual=tx[5], larga=tx[6], rango=tx[8].replace(" - ", " al "))
    la = (GEN / "top-languages.svg").read_text(encoding="utf-8")
    d["lang"] = [(html.unescape(n), float(p)) for n, p in re.findall(r'<text data-testid="lang-name"[^>]*>\s*(.+?) ([\d.]+)%\s*</text>', la)]
    if not d["lang"]: raise SystemExit("No se encontraron lenguajes en top-languages.svg")
    sn = (GEN / "contribution-snake.svg").read_text(encoding="utf-8")
    nivel = {c: int(n) for c, n in re.findall(r"\.c\.(\w+)\{fill:var\(--c(\d)\)", sn)}
    dias = [(int(x) // 16, int(y) // 16, nivel.get(c, 0)) for c, x, y in re.findall(r'<rect class="c ?(\w*)" x="(\d+)" y="(\d+)"', sn)]
    if len(dias) < 360 or max(y for _, y, _ in dias) != 6 or not any(n for *_, n in dias): raise SystemExit("Formato inesperado en contribution-snake.svg")
    d["dias"] = dias
    return d

def calendario(dias, x, y, c, desde, hasta, hoy):
    """Una casilla por día y una columna por semana, con el mes encima de su primera semana completa."""
    ult = max(s for s, *_ in dias); fin = max(f for s, f, _ in dias if s == ult)
    o, previo, libre = "", None, -99
    for s in range(desde, hasta):
        dom = hoy - datetime.timedelta(days=(ult - s) * 7 + fin)
        if dom.month != previo and previo is not None or (s == desde and dom.day <= 14):
            px = x + (s - desde) * c
            if px - libre > 44 and hasta - s > 1: o += T(MESES[dom.month - 1], px, y - 12, 21, SUAVE); libre = px
        previo = dom.month
    l = c * .8
    for k, color in enumerate(NIVELES):
        d = "".join(f"M{x+(s-desde)*c:.1f} {y+f*c:.1f}h{l:.1f}v{l:.1f}h-{l:.1f}z" for s, f, n in dias if n == k and desde <= s < hasta)
        if d: o += f'<path d="{d}" fill="{color}" stroke="{color}" stroke-width="{c*.12:.1f}" stroke-linejoin="round"/>'
    # Un destello recorre las semanas, solo por encima de las casillas.
    todas = "".join(f"M{x+(s-desde)*c:.1f} {y+f*c:.1f}h{l:.1f}v{l:.1f}h-{l:.1f}z" for s, f, _ in dias if desde <= s < hasta)
    an = (hasta - desde) * c
    return o + f'<clipPath id="dias{desde}"><path d="{todas}"/></clipPath><g clip-path="url(#dias{desde})"><rect x="{x-160}" y="{y}" width="160" height="{7*c:.1f}" fill="url(#destello)" class="de" style="--r:{an+160:.0f}px"/></g>'

def panel(d, movil, hoy):
    w, mx = (600, 40) if movil else (1200, 56); an = w - 2 * mx; o = ""
    uno = lambda n, a, b: (n, a if n == "1" else b)
    grandes = [(d["commits"], "commits en total"), (d["total"], f'contribuciones desde el {d["desde"]}'), (d["larga"], "días seguidos, mi racha más larga")]
    chicas = [uno(d["stars"], "estrella", "estrellas"), uno(d["prs"], "pull request", "pull requests"), uno(d["issues"], "issue", "issues"),
              uno(d["contribs"], "aporte a otro repo", "aportes a otros repos"), uno(d["actual"], "día de racha actual", "días de racha actual")]
    chicas = [c for c in chicas if c[0] != "0"]
    if movil:
        for k, (n, a) in enumerate(grandes):
            y = 98 + k * 92; o += f'<g class="ci" style="animation-delay:{k*.35}s">{T(n, mx, y, 64, "currentColor", "t")}</g>' + lineas(ls := parrafo(a, 27, 310), 224, y - 8 - (len(ls) - 1) * 26, 27, SUAVE, salto=1.25)
        y = 364
    else:
        for k, (n, a) in enumerate(grandes): o += f'<g class="ci" style="animation-delay:{k*.35}s">{T(n, mx + k * 376, 124, 78, "currentColor", "t")}</g>' + lineas(parrafo(a, 25, 300), mx + k * 376, 168, 25, SUAVE)
        y = 268
    cols = max(s for s, *_ in d["dias"]) + 1
    if movil:
        mitad = (cols + 1) // 2; c = round((an + 4) / mitad, 2)
        for a, b in ((0, mitad), (mitad, cols)): o += calendario(d["dias"], mx + 1, y, c, a, b, hoy); y = round(y + 7 * c + 52)
        y -= 52
    else: c = round((an + 4) / cols, 2); o += calendario(d["dias"], mx + 1, y, c, 0, cols, hoy); y = round(y + 7 * c)
    y += 38; xl = w - mx - ancho("Más", 21)
    o += T("Más", xl, y, 21, SUAVE) + "".join(f'<rect x="{xl-12-(5-i)*24:.1f}" y="{y-16}" width="18" height="18" rx="3" fill="{n}"/>' for i, n in enumerate(NIVELES)) + T("Menos", xl - 22 - 120, y, 21, SUAVE, "p", "f")
    o += T("Contribuciones por día" if movil else "Contribuciones por día en el último año", mx, y, 21, SUAVE)
    if movil:
        y += 70
        for k, (n, a) in enumerate(chicas): o += T(n, mx, y + k * 46, 27, ACENTO, "t") + T(a, mx + 60, y + k * 46, 26)
        y += max(len(chicas) - 1, 0) * 46
    else:
        y += 74; anchos = [ancho(n, 31, "t") + 12 + ancho(a, 24) for n, a in chicas]; x = mx
        for k, ((n, a), q) in enumerate(zip(chicas, anchos)):
            if len(chicas) < 4: x = mx + k * 376          # alineadas con las cifras grandes
            o += T(n, x, y, 31, ACENTO, "t") + T(a, x + ancho(n, 31, "t") + 12, y, 24); x += q + (an - sum(anchos)) / max(len(chicas) - 1, 1)
    y += 78; o += T("Lenguajes más usados", mx, y, 27, TEXTO, "t"); y += 26
    tot, x = sum(p for _, p in d["lang"]), mx; barra = ""
    for (n, p), col in zip(d["lang"], TONOS): q = an * p / tot; barra += f'<rect x="{x:.1f}" y="{y}" width="{max(q-3, 1):.1f}" height="16" fill="{col}"/>'; x += q
    o += f'<g clip-path="url(#barra)">{barra}</g>'; defs = f'<clipPath id="barra"><rect x="{mx}" y="{y}" width="{an}" height="16" rx="8" class="ba"/></clipPath><linearGradient id="destello"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".6" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    y += 16; g = 2 if movil else 4
    for k, ((n, p), col) in enumerate(zip(d["lang"], TONOS)):
        lx, ly = mx + (k % g) * an / g, y + 46 + (k // g) * 40; n = "Jupyter" if n == "Jupyter Notebook" else n
        o += f'<circle cx="{lx+8:.1f}" cy="{ly-8}" r="8" fill="{col}"/>' + T(n, lx + 28, ly, 24) + T(f"{p:.1f} %".replace(".", ","), lx + 28 + ancho(n, 24) + 10, ly, 24, SUAVE)
    h = y + 46 + ((len(d["lang"]) - 1) // g) * 40 + 46
    css = (".de{animation:de 6s ease-in-out infinite}@keyframes de{70%,100%{transform:translateX(var(--r))}}"
           f".ba{{transform-origin:{mx}px 0;animation:ba 9s cubic-bezier(.3,.7,.2,1) infinite}}@keyframes ba{{0%{{transform:scaleX(0)}}22%,100%{{transform:none}}}}"
           f".ci{{color:{TEXTO};animation:ci 6s infinite}}@keyframes ci{{0%,30%,100%{{color:{TEXTO}}}12%{{color:{ACENTO}}}}}")
    tit = f'{d["commits"]} commits, {d["total"]} contribuciones, racha más larga de {d["larga"]} días'
    documento(f"assets/generated/telemetria{'-movil' if movil else ''}.svg", w, h, tit, fondo(w, h) + o, css, defs=defs)
    return w, h

if __name__ == "__main__":
    datos = leer(); print({k: v for k, v in datos.items() if k != "dias"}, len(datos["dias"]), "días")
    hoy = datetime.datetime.now(datetime.timezone.utc).date()
    for m in (False, True): print(panel(datos, m, hoy))
