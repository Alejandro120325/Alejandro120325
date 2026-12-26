"""Une las tarjetas de assets/generated en un panel a todo el ancho del README.

Lee github-stats.svg, contribution-streak.svg y top-languages.svg, que genera la
acción "Refresh profile dashboard", y escribe telemetria.svg y telemetria-movil.svg.
Si una tarjeta cambia de formato, falla y el panel anterior se conserva.
"""
import html, pathlib, re
from arte_perfil import F
from sistema import AMBAR, LINEA, NIEVE, NOCHE, ORO, PANEL, SUAVE, T, documento

GEN = pathlib.Path(__file__).resolve().parent.parent / "assets" / "generated"
# Del lenguaje más usado al menos usado; la leyenda sigue el mismo orden.
TONOS = ("#F2C14E", "#E6EDF3", "#B8922B", "#A7B1CC", "#7D6420", "#7585BF", "#574A2A", "#4A5A9A")

def leer():
    st = (GEN / "github-stats.svg").read_text(encoding="utf-8")
    d = {}
    for k in ("stars", "commits", "prs", "issues", "contribs"):
        d[k] = re.search(rf'data-testid="{k}"[^>]*>\s*([^<]+?)\s*<', st).group(1)
    tx = [html.unescape(t).strip() for t in re.findall(r"<text[^>]*>\s*([^<]*?)\s*</text>", (GEN / "contribution-streak.svg").read_text(encoding="utf-8"))]
    if len(tx) != 9 or tx[1] != "Contribuciones Totales" or tx[3] != "Racha Actual" or tx[7] != "Racha Más Larga":
        raise SystemExit(f"Formato inesperado en contribution-streak.svg: {tx}")
    d.update(total=tx[0], desde=tx[2].split(" - ")[0], actual=tx[5], larga=tx[6], rango=tx[8].replace(" - ", " al "))
    la = (GEN / "top-languages.svg").read_text(encoding="utf-8")
    d["lang"] = [(TONOS[k % len(TONOS)], html.unescape(n), float(p)) for k, (_, n, p) in enumerate(re.findall(r'<circle[^>]*fill="(#[0-9a-fA-F]{3,6})"[^>]*/>\s*<text data-testid="lang-name"[^>]*>\s*(.+?) ([\d.]+)%\s*</text>', la))]
    if not d["lang"]:
        raise SystemExit("No se encontraron lenguajes en top-languages.svg")
    return d

def contador(n, x, y, z, color, idc):
    """Cifra que da una vuelta completa, como un cuentakilómetros. Empieza y termina en su valor real."""
    f, o, css = F[800], "", ""
    alto = z * 1.1
    cifra = max(f.ancho(c, z) for c in "0123456789")
    for k, ch in enumerate(n):
        if not ch.isdigit():
            o += T(ch, x, y, z, color, 800); x += f.ancho(ch, z); continue
        v, c = int(ch), f"{idc}{k}"
        tira = "".join(T(str((v + q) % 10), x + cifra / 2, y - q * alto, z, color, 800, "m") for q in range(11))
        css += f"@keyframes {c}{{0%,2%{{transform:none}}{14+k*4}%,100%{{transform:translateY({10*alto:.1f}px)}}}}.{c}{{animation:{c} 14s cubic-bezier(.2,.75,.2,1) infinite}}"
        o += f'<clipPath id="{c}"><rect x="{x:.1f}" y="{y-z*.86:.1f}" width="{cifra:.1f}" height="{z*1.02:.1f}"/></clipPath><g clip-path="url(#{c})"><g class="{c}">{tira}</g></g>'
        x += cifra
    return o, css

def panel(d, movil):
    w = 600 if movil else 1200
    css, c = "", ""
    grandes = [(d["commits"], "commits", "en total", AMBAR, "a"), (d["total"], "contribuciones", f'desde el {d["desde"]}', NIEVE, "b"), (d["larga"], "días seguidos", 'racha más larga' if movil else f'racha más larga, {d["rango"]}', ORO, "c")]
    uno = lambda n, a, b: (n, a if n == "1" else b)
    chicas = [uno(d["stars"], "estrella", "estrellas"), uno(d["prs"], "pull request", "pull requests"), uno(d["issues"], "issue", "issues"),
              uno(d["contribs"], "aporte a otro repo", "aportes a otros repos"), uno(d["actual"], "día de racha actual", "días de racha actual")]
    if movil:
        for k, (n, a, b, col, i) in enumerate(grandes):
            y = 122 + k * 148
            g, s = contador(n, 36, y, 104, col, i); c += g; css += s
            tx = 262
            c += T(a, tx, y - 38, 36, NIEVE, 800) + T(b, tx, y - 4, 22, SUAVE) + f'<path d="M36 {y+38}H564" class="pista"/><path d="M36 {y+38}H564" pathLength="100" stroke="{col}" class="dato" style="animation-delay:-{k}s"/>'
        for k, (n, a) in enumerate(chicas):
            x, y = 36 + (k % 2) * 270, 520 + (k // 2) * 56
            c += T(n, x, y, 38, ORO, 800) + T(a, x + F[800].ancho(n, 38) + 11, y - 2, 23, SUAVE)
        by, bx, bw, bh, cols, paso, zl = 714, 36, 528, 30, 2, 44, 23
    else:
        for k, (n, a, b, col, i) in enumerate(grandes):
            x = 56 + k * 376
            g, s = contador(n, x, 148, 124, col, i); c += g; css += s
            c += T(a, x + 2, 196, 34, NIEVE, 800) + T(b, x + 2, 228, 21, SUAVE)
            if k: c += f'<path d="M{x-38} 52V228" class="pista"/><path d="M{x-38} 52V228" pathLength="100" stroke="{col}" class="dato" style="animation-delay:-{k}s"/>'
        c += f'<path d="M56 262H1144" class="pista"/><path d="M56 262H1144" pathLength="100" stroke="{ORO}" class="dato largo"/>'
        anchos = [F[800].ancho(n, 38) + 11 + F[500].ancho(a, 23) for n, a in chicas]
        hueco, x = (1088 - sum(anchos)) / (len(chicas) - 1), 56
        for (n, a), an in zip(chicas, anchos):
            c += T(n, x, 316, 38, ORO, 800) + T(a, x + F[800].ancho(n, 38) + 11, 314, 23, SUAVE); x += an + hueco
        by, bx, bw, bh, cols, paso, zl = 392, 56, 1088, 34, 4, 42, 23
    c += T("Lenguajes más usados", bx, by - 16, 27, NIEVE, 800)
    tot, x, tramos = sum(p for *_, p in d["lang"]), bx, ""
    for col, _, p in d["lang"]:
        an = bw * p / tot
        tramos += f'<rect x="{x:.1f}" y="{by}" width="{an+.6:.1f}" height="{bh}" fill="{col}"/>'; x += an
    c += (f'<clipPath id="barra"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh/2}" class="crece"/></clipPath><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="{bh/2}" fill="{LINEA}"/>'
          f'<g clip-path="url(#barra)">{tramos}<rect x="{bx-160}" y="{by}" width="160" height="{bh}" fill="url(#brillo)" class="mv pasa"/></g>')
    for k, (col, n, p) in enumerate(d["lang"]):
        lx, ly = bx + (k % cols) * (bw / cols), by + bh + 42 + (k // cols) * paso
        c += f'<circle cx="{lx+9}" cy="{ly-8}" r="8" fill="{col}" stroke="{NIEVE}" stroke-opacity=".55" stroke-width="1.5"/>'
        n = "Jupyter" if n == "Jupyter Notebook" else n
        c += T(n, lx + 27, ly, zl) + T(f"{p:.1f} %".replace(".", ","), lx + 27 + F[500].ancho(n, zl) + 10, ly, zl, SUAVE)
    h = by + bh + 42 + ((len(d["lang"]) - 1) // cols) * paso + 38
    css += (".pista{stroke:#2C3866;stroke-width:3;fill:none}.dato{fill:none;stroke-width:3.5;stroke-linecap:round;stroke-dasharray:14 86;animation:dato 3.4s linear infinite}.largo{stroke-dasharray:7 93}@keyframes dato{from{stroke-dashoffset:114}to{stroke-dashoffset:14}}"
            f".crece{{transform-box:fill-box;transform-origin:left;animation:crece 2.5s cubic-bezier(.2,.75,.2,1)}}@keyframes crece{{from{{transform:scaleX(0)}}}}"
            f".pasa{{animation:pasa 5s ease-in-out infinite}}@keyframes pasa{{40%,100%{{transform:translateX({bw+320}px)}}}}"
            )
    defs = f'<linearGradient id="fondo" x2="1" y2="1"><stop stop-color="{NOCHE}"/><stop offset="1" stop-color="{PANEL}"/></linearGradient><linearGradient id="brillo"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    tit = f'{d["commits"]} commits, {d["total"]} contribuciones, racha más larga de {d["larga"]} días'
    documento(f"assets/generated/telemetria{'-movil' if movil else ''}.svg", w, h, tit, f'<rect width="{w}" height="{h}" fill="url(#fondo)"/>{c}', css, defs, quieto=".dato{opacity:0}")
    return w, h

if __name__ == "__main__":
    datos = leer()
    print(datos)
    for m in (False, True):
        print(panel(datos, m))
