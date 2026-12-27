"""Identidad visual del perfil: colores, texto en trazos y utilidades para los SVG.

Los SVG de un README no pueden cargar fuentes ni imágenes externas, así que el texto
se dibuja con trazos y las capturas van incrustadas. Cada letra se define una sola vez
por archivo y se reutiliza con <use> para que pesen poco.
"""
import base64, os, pathlib, random
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FUENTES = pathlib.Path(__file__).resolve().parent / "fuentes"

# FONDO y HORIZONTE forman el degradado; ACENTO destaca; TRAZO dibuja iconos y circuitos.
PALETAS = {
    "pizarra": dict(FONDO="#0F131C", HORIZONTE="#2B3961", PANEL="#181E2B", LINEA="#3B4969", TEXTO="#F3F6FF", SUAVE="#B3BED7", ACENTO="#8AD6FF", TRAZO="#B9A8FA",
                    NIVELES=("#262F42", "#40557F", "#6385C6", "#A9C6F5", "#8AD6FF"), TONOS=("#8AD6FF", "#B9A8FA", "#8CE3C4", "#F6F8FF", "#FFB0A1", "#6C93F0", "#F2A6CF", "#AEB9CE")),
    "indigo": dict(FONDO="#10132B", HORIZONTE="#2F3A82", PANEL="#191E40", LINEA="#3D4888", TEXTO="#F4F6FF", SUAVE="#B7BFE4", ACENTO="#A9F0C8", TRAZO="#A7B4FF",
                    NIVELES=("#272E5A", "#43529F", "#6D80E2", "#B9C5FF", "#A9F0C8"), TONOS=("#A9F0C8", "#8FA0FF", "#FFB3A6", "#F7F8FF", "#CFB4FF", "#66BCF5", "#F4A9CF", "#B0B8D6")),
}
globals().update(PALETAS[os.environ.get("PALETA", "pizarra")])

# ---------- Texto ----------
class Fuente:
    def __init__(self, archivo):
        self.f = TTFont(FUENTES / f"{archivo}-normal.woff")
        self.g, self.c, self.h, self.u = self.f.getGlyphSet(), self.f.getBestCmap(), self.f["hmtx"], self.f["head"].unitsPerEm
    def ancho(self, s, z): return sum(self.h[self.c[ord(ch)]][0] for ch in s if ord(ch) in self.c) * z / self.u

# t: títulos y c: detalles, con letra de programación; p: texto; q: texto destacado.
F = {"t": Fuente("jetbrains-mono-latin-700"), "c": Fuente("jetbrains-mono-latin-500"), "p": Fuente("hanken-grotesk-latin-500"), "q": Fuente("hanken-grotesk-latin-600")}
_usadas = set()

def ancho(s, z, f="p"): return F[f].ancho(s, z)

def T(s, x, y, z, color=TEXTO, f="p", ancla="i", extra=""):
    fu = F[f]; x -= {"i": 0, "m": fu.ancho(s, z) / 2, "f": fu.ancho(s, z)}[ancla]
    e, px, o = z / fu.u, 0, ""
    for ch in s:
        if ord(ch) not in fu.c: raise SystemExit(f"La fuente no tiene {ch!r} (en {s!r})")
        if ch != " ":
            _usadas.add((f, ch)); o += f'<use href="#{f}{ord(ch):x}"' + (f' x="{px}"' if px else "") + "/>"
        px += fu.h[fu.c[ord(ch)]][0]
    return f'<g fill="{color}" transform="translate({x:.1f} {y:.1f}) scale({e:.4f} -{e:.4f})"{" " + extra if extra else ""}>{o}</g>'

def descifrar(s, x, y, z, color, tot, ini, dur, id="d", ancla="m", f="t"):
    """Cada letra pasa por símbolos de código antes de fijarse, de izquierda a derecha.

    Se repite cada `tot` segundos. El primer fotograma ya muestra el texto completo.
    """
    x -= {"i": 0, "m": ancho(s, z, f) / 2}[ancla]; azar = random.Random(s); paso = dur * .6 / len(s); fijas = ruido = css = ""
    for i, ch in enumerate(s):
        px = x + ancho(s[:i], z, f)
        if ch == " ": continue
        a, b = 100 * (ini + i * paso * .35) / tot, 100 * (ini + dur * .4 + i * paso) / tot
        k = f"{id}{i}"
        fijas += T(ch, px, y, z, color, f, extra=f'class="{k}"')
        ruido += f'<g class="{k}r">' + "".join(T(azar.choice("01<>{}[]/=+*#;"), px, y, z, (ACENTO, TRAZO)[(i + j) % 2], f, extra=f'class="rz" style="animation-delay:-{j*.16:.2f}s"') for j in range(3)) + "</g>"
        css += (f".{k}{{animation:{k} {tot}s step-end infinite}}@keyframes {k}{{0%{{opacity:1}}{a:.2f}%{{opacity:0}}{b:.2f}%{{opacity:1}}}}"
                f".{k}r{{opacity:0;animation:{k}r {tot}s step-end infinite}}@keyframes {k}r{{0%{{opacity:0}}{a:.2f}%{{opacity:1}}{b:.2f}%{{opacity:0}}}}")
    return fijas + ruido, css + ".rz{opacity:0;animation:rz .48s step-end infinite}@keyframes rz{0%{opacity:1}33.3%{opacity:0}}"

def parrafo(s, z, maximo, f="p"):
    """Mínimo de líneas, con largos parecidos."""
    def cortar(m):
        ls = [""]
        for p in s.split():
            c = (ls[-1] + " " + p).strip()
            if ancho(c, z, f) <= m or not ls[-1]: ls[-1] = c
            else: ls.append(p)
        return ls
    n, m = len(cortar(maximo)), maximo
    while m > 60 and len(cortar(m - 6)) == n and max(ancho(l, z, f) for l in cortar(m - 6)) <= m - 6: m -= 6
    return cortar(m)

def lineas(ls, x, y, z, color=TEXTO, f="p", ancla="i", salto=1.36):
    return "".join(T(l, x, y + k * z * salto, z, color, f, ancla) for k, l in enumerate(ls))

def _glifos():
    o = ""
    for f, ch in sorted(_usadas):
        fu = F[f]; p = SVGPathPen(fu.g, ntos=lambda v: str(round(v)))
        fu.g[fu.c[ord(ch)]].draw(p); o += f'<path id="{f}{ord(ch):x}" pathLength="1" d="{p.getCommands()}"/>'
    _usadas.clear(); return o

# ---------- Piezas ----------
def documento(ruta, w, h, titulo, cuerpo, css="", radio=16, aire=4, defs="", quieto=""):
    """`aire` es el margen transparente a los lados: separa las tarjetas y alinea sus bordes.

    Con "reducir movimiento" se detienen los desplazamientos grandes y los acercamientos
    (clase mv); siguen los fundidos, los trazos y los movimientos pequeños.
    """
    (RAIZ / ruta).parent.mkdir(parents=True, exist_ok=True)
    estilo = f"<style>{css}@media (prefers-reduced-motion:reduce){{.mv{{animation:none!important}}{quieto}}}</style>" if css else ""
    (RAIZ / ruta).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+2*aire}" height="{h}" viewBox="{-aire} 0 {w+2*aire} {h}" role="img"><title>{titulo}</title>'
        f'<defs><clipPath id="marco"><rect width="{w}" height="{h}" rx="{radio}"/></clipPath>{defs}{_glifos()}</defs>'
        f'{estilo}<g clip-path="url(#marco)">{cuerpo}</g></svg>\n', encoding="utf-8")

def fondo(w, h, color=None): return f'<rect width="{w}" height="{h}" fill="{color or PANEL}"/>'

def imagen(nombre, x, y, w, h, extra=""):
    b = base64.b64encode((RAIZ / "assets" / "perfil" / "capturas" / f"{nombre}.webp").read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMin slice" href="data:image/webp;base64,{b}"{" " + extra if extra else ""}/>'

def boton(s, x, y, z):
    """Botón alineado a la derecha en x."""
    an, al = ancho(s, z, "q") + z * 1.7, z * 2.1
    return f'<rect x="{x-an:.1f}" y="{y:.1f}" width="{an:.1f}" height="{al:.1f}" rx="{al/2:.1f}" fill="{ACENTO}"/>' + T(s, x - an + z * .85, y + al * .665, z, FONDO, "q")

def tira(nombre, id, x, y, w, h, n, seg, vaiven=False, extra=""):
    """Tira de fotogramas: devuelve el dibujo y su CSS."""
    o = f'<svg x="{x}" y="{y}" width="{w}" height="{h}" {extra}>{imagen(nombre, 0, 0, w * n, h, f"""class="{id}" """).replace("xMidYMin slice", "none")}</svg>'
    fin = w * (n - 1) if vaiven else w * n
    return o, f".{id}{{animation:{id} {seg}s steps({n - 1 if vaiven else n}{',end' if not vaiven else ',jump-none'}) infinite{' alternate' if vaiven else ''}}}@keyframes {id}{{to{{transform:translateX(-{fin:g}px)}}}}"

def pistas(caminos, seg=5, grosor=2, prefijo="c"):
    """Circuito: trazos fijos y, sobre ellos, pulsos de luz que los recorren."""
    o = "".join(f'<path d="{d}"/>' for d in caminos)
    p = "".join(f'<path d="{d}" pathLength="100" class="{prefijo}p" style="animation-delay:-{(k*1.37)%seg:.2f}s"/>' for k, d in enumerate(caminos))
    css = f".{prefijo}p{{stroke-dasharray:5 105;stroke-dashoffset:5;animation:{prefijo}p {seg}s linear infinite}}@keyframes {prefijo}p{{70%,to{{stroke-dashoffset:-100}}}}"
    return f'<g fill="none" stroke="{LINEA}" stroke-width="{grosor}">{o}</g><g fill="none" stroke="{ACENTO}" stroke-width="{grosor*1.6}" stroke-linecap="round">{p}</g>', css

def icono(nombre, x, y, lado, color=TEXTO):
    d = (RAIZ / "scripts" / "iconos" / f"{nombre}.svg").read_text(encoding="utf-8").split(' d="')[1].split('"')[0]
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({lado/24:.3f})" fill="{color}" d="{d}"/>'
