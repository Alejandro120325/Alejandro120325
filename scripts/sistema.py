"""Sistema visual del README v2: paleta, texto en trazos y plantilla SVG.

Cada letra se define una sola vez por archivo y se reutiliza con <use>, así los
SVG pesan mucho menos que con un trazo por letra. Con "reducir movimiento" solo
quedan los cambios suaves de color u opacidad; todo lo demás se ve en su estado final.
"""
import pathlib
from fontTools.pens.svgPathPen import SVGPathPen
import arte_perfil as arte
from arte_perfil import F

RAIZ = pathlib.Path(__file__).resolve().parent.parent
NOCHE, TINTA, ORO, AMBAR, NIEVE = "#0A0F24", "#0D1117", "#D4AF37", "#F2C14E", "#E6EDF3"
SUAVE, PANEL, LINEA = "#A7B1CC", "#131B3A", "#2C3866"      # tonos del azul marino
SUAVES = ".es,.lt,.oro,.fo,.led,.once,.seis,.e0,.e1,.e2"
_usadas = {}

def ancho(s, z, peso=500): return F[peso].ancho(s, z)

def T(s, x, y, z, color=NIEVE, peso=500, ancla="i", extra="", por_letra=None):
    f = F[peso]
    s = "".join(c for c in s if ord(c) in f.c)
    x -= {"i": 0, "m": f.ancho(s, z) / 2, "f": f.ancho(s, z)}[ancla]
    e, px, o, k = z / f.u, 0, "", 0
    for ch in s:
        if ch != " ":
            i = f"{ {500: 'a', 800: 'b', 'mono': 'm'}[peso] }{ord(ch):x}"
            _usadas[i] = (peso, ch)
            o += f'<use href="#{i}"' + (f' x="{px}"' if px else "") + (" " + por_letra(k) if por_letra else "") + "/>"; k += 1
        px += f.h[f.c[ord(ch)]][0]
    return f'<g fill="{color}" transform="translate({x:.1f} {y:.1f}) scale({e:.4f} -{e:.4f})"{" " + extra if extra else ""}>{o}</g>'

def _glifos():
    o = ""
    for i, (peso, ch) in sorted(_usadas.items()):
        f = F[peso]; p = SVGPathPen(f.g, ntos=lambda v: str(round(v)))
        f.g[f.c[ord(ch)]].draw(p); o += f'<path id="{i}" d="{p.getCommands()}"/>'
    _usadas.clear()
    return o

def documento(ruta, w, h, titulo, cuerpo, css="", defs="", radio=20, quieto="", borde=True, aire=4):
    """`aire` es el margen transparente a los lados: separa las tarjetas y alinea sus bordes."""
    marco = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{radio-1}" fill="none" stroke="{ORO}" stroke-opacity=".32" stroke-width="2"/>' if borde else ""
    (RAIZ / ruta).parent.mkdir(parents=True, exist_ok=True)
    (RAIZ / ruta).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+2*aire}" height="{h}" viewBox="{-aire} 0 {w+2*aire} {h}" role="img"><title>{titulo}</title>'
        f'<defs><clipPath id="marco"><rect width="{w}" height="{h}" rx="{radio}"/></clipPath>{_glifos()}{defs}</defs>'
        f'<style>{css}@media (prefers-reduced-motion:reduce){{*:not({SUAVES}){{animation:none!important}}{quieto}}}</style>'
        f'<g clip-path="url(#marco)">{cuerpo}</g>{marco}</svg>\n', encoding="utf-8")

def parrafo(s, z, maximo, peso=500):
    """Parte el texto en el mínimo de líneas y las deja de largo parecido."""
    def cortar(m):
        ls = [""]
        for p in s.split():
            c = (ls[-1] + " " + p).strip()
            if ancho(c, z, peso) <= m or not ls[-1]: ls[-1] = c
            else: ls.append(p)
        return ls
    n, m = len(cortar(maximo)), maximo
    while m > 60 and len(cortar(m - 6)) == n and max(ancho(l, z, peso) for l in cortar(m - 6)) <= m - 6: m -= 6
    return cortar(m)

def icono(nombre, x, y, lado, color=NIEVE):
    s = (RAIZ / "scripts" / "iconos" / f"{nombre}.svg").read_text(encoding="utf-8")
    d = s.split(' d="')[1].split('"')[0]
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({lado/24:.3f})" fill="{color}" d="{d}"/>'

# Las ilustraciones conservan su dibujo; solo sus colores pasan a la paleta del perfil.
COLORES = {
    "folio": {"#2A1512": PANEL, "#5B2F1E": "#8F7628", "#7A2E22": ORO, "#8C3B2E": ORO, "#C98B3A": "#3D4C8A", "#2F5D50": LINEA, "#E3C98F": AMBAR, "#4A3B6B": NIEVE, "#B65A3A": "#5C6CAE"},
    "museo": {"#4B2A35": PANEL, "#3A2430": NOCHE, "#6E3F46": "#24305F", "#8A555A": "#3D4C8A", "#E9D8C3": SUAVE, "#F6E9D6": NIEVE},
    "geokipu": {"#0E3230": PANEL, "#2C6A66": LINEA, "#4FA29B": "#5C6CAE", "#FF8A5C": NIEVE, "#8FE3C8": NIEVE},
    "educosmos": {"#0B0B26": NOCHE, "#D9713C": ORO},
    "waffles": {"#F5B9A8": PANEL, "#C97B2C": ORO, "#A55C1B": "#A88524", "#58A89B": AMBAR, "#FFF4D6": NIEVE},
    "vigia": {"#FF7A66": AMBAR, "#FFB3A3": "#F7DE9A", "#2D5BD0": LINEA, "#F6F4EC": NIEVE},
}

def ilustracion(funcion, *args):
    """Dibuja una escena original de arte_perfil con la paleta del perfil, sin escribir archivos."""
    piezas = {}
    def captura(nombre, w, h, titulo, cuerpo, css="", defs="", radio=20):
        for a, b in COLORES.get(funcion.__name__, {}).items(): cuerpo, defs = cuerpo.replace(a, b), defs.replace(a, b)
        piezas[nombre] = (w, h, cuerpo, css, defs)
    previo = arte.svg, arte.T
    arte.svg, arte.T = captura, T
    try: funcion(*args)
    finally: arte.svg, arte.T = previo
    return piezas
