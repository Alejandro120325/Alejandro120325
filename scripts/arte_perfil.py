"""Genera las ilustraciones animadas del README (assets/arte/*.svg).

Uso:
    npm i @fontsource/bricolage-grotesque
    pip install fonttools
    python scripts/arte_perfil.py node_modules/@fontsource/bricolage-grotesque/files

El texto se convierte en trazos para que se vea igual en cualquier dispositivo.
Cada pieza sale en dos tamaños: escritorio (1200 px) y móvil (600 px).
Con "reducir movimiento" activado solo se detienen los desplazamientos grandes (.mv).
"""
import math, pathlib, random, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "arte"
OUT.mkdir(parents=True, exist_ok=True)
NOCHE, INDIGO, BRASA, ORO, NIEVE, ALERTA, OK = "#0A0F24", "#1C2554", "#D9713C", "#F2C14E", "#EEF2FF", "#FF7A66", "#7FD6A4"
SUAVE = "#A9B4DC"

class Fuente:
    def __init__(self, peso):
        self.f = TTFont(SRC / f"bricolage-grotesque-latin-{peso}-normal.woff")
        self.g, self.c, self.h = self.f.getGlyphSet(), self.f.getBestCmap(), self.f["hmtx"]
        self.u = self.f["head"].unitsPerEm
    def ancho(self, s, z): return sum(self.h[self.c[ord(ch)]][0] for ch in s) * z / self.u
    def letra(self, ch, x, y, z):
        p = SVGPathPen(self.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        e = z / self.u
        self.g[self.c[ord(ch)]].draw(TransformPen(p, (e, 0, 0, -e, x, y)))
        return p.getCommands()
F = {p: Fuente(p) for p in (500, 800)}

def T(s, x, y, z, color=NIEVE, peso=500, ancla="i", extra=""):
    f = F[peso]; w = f.ancho(s, z)
    x -= {"i": 0, "m": w / 2, "f": w}[ancla]
    d = ""
    for ch in s:
        d += f.letra(ch, x, y, z); x += f.ancho(ch, z)
    return f'<path fill="{color}" d="{d}" {extra}/>'

def svg(nombre, w, h, titulo, cuerpo, css="", defs="", radio=20):
    base = "@media (prefers-reduced-motion:reduce){.mv{animation:none!important}}"
    (OUT / nombre).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f'<title>{titulo}</title><defs><clipPath id="marco"><rect width="{w}" height="{h}" rx="{radio}"/></clipPath>{defs}</defs>'
        f'<style>{css}{base}</style><g clip-path="url(#marco)">{cuerpo}</g></svg>\n', encoding="utf-8")

def sierra(w, base, alto, paso, semilla):
    r = random.Random(semilla); x = -20; p = [f"M-20 {base+400}"]
    while x < w + paso:
        p.append(f"L{x:.0f} {base - r.random()*alto:.0f}"); x += paso * (.6 + r.random() * .8)
    return " ".join(p) + f" L{w+60} {base+400}Z"

def volcan(cx, cima, base, ancho):
    k = base - cima
    cono = f"M{cx-ancho} {base}Q{cx-ancho*.32} {base-k*.42} {cx-26} {cima}L{cx+22} {cima+3}Q{cx+ancho*.34} {base-k*.40} {cx+ancho} {base}Z"
    n = k * .42
    nieve = (f"M{cx-26} {cima}L{cx+22} {cima+3}Q{cx+38} {cima+n*.55} {cx+66} {cima+n*.92}L{cx+44} {cima+n*.74}L{cx+30} {cima+n*1.05}"
             f"L{cx+10} {cima+n*.7}L{cx-8} {cima+n*1.12}L{cx-26} {cima+n*.72}L{cx-50} {cima+n}L{cx-70} {cima+n*.94}Q{cx-42} {cima+n*.5} {cx-26} {cima}Z")
    return cono, nieve

def luces(w, y0, y1, n, semilla):
    r = random.Random(semilla); o = ""
    for i in range(n):
        x, y = r.random() * w, y0 + (r.random() ** .7) * (y1 - y0)
        o += f'<rect x="{x:.0f}" y="{y:.0f}" width="{r.choice((2,3,3,4))}" height="{r.choice((2,3,4))}" fill="{r.choice(("#FFD98A","#FFE9BD",ORO,"#FFB869"))}" class="lz" style="animation-delay:-{r.random()*7:.1f}s"/>'
    return o

def teleferico(x1, y1, x2, y2, dur=26):
    o = f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{NIEVE}" stroke-opacity=".35" stroke-width="1.5"/>'
    for i in range(3):
        o += (f'<g class="cabina" style="animation-delay:-{i*dur/3:.1f}s"><g transform="translate({x1} {y1})"><path d="M0 0v9" stroke="{NIEVE}" stroke-width="1.5"/>'
              f'<rect x="-10" y="9" width="20" height="15" rx="4" fill="{ORO}"/><rect x="-7" y="12" width="14" height="6" rx="1.5" fill="{NOCHE}"/></g></g>')
    return o, f".cabina{{animation:sube {dur}s linear infinite}}@keyframes sube{{0%{{transform:none;opacity:0}}6%,94%{{opacity:1}}100%{{transform:translate({x2-x1}px,{y2-y1}px);opacity:0}}}}"

LZ = ".lz{animation:lz 7s ease-in-out infinite}@keyframes lz{0%,100%{opacity:.95}45%{opacity:.25}60%{opacity:1}}"

# ---------- Banner ----------
def banner(movil):
    w, h = (600, 660) if movil else (1200, 460)
    r = random.Random(4)
    suelo = h - 92
    est = "".join(f'<circle cx="{r.random()*w:.0f}" cy="{r.random()*(suelo-120):.0f}" r="{r.choice((.9,1.2,1.7,2.2))}" fill="{NIEVE}" class="es" style="animation-delay:-{r.random()*6:.1f}s"/>' for _ in range(70 if movil else 110))
    vx = 170 if movil else 815
    cono, nieve = volcan(vx, suelo - (190 if movil else 158), suelo + 30, 250 if movil else 330)
    tx, ty = (485, suelo - 128) if movil else (1040, suelo - 172)   # torre del vigía
    esc = .85 if movil else 1.1
    haz = f'<g transform="translate({tx} {ty})"><g class="mv haz"><path d="M0 0L-1300 -150L-1300 130Z" fill="url(#haz)"/></g><circle r="64" fill="url(#halo)" class="faro"/></g>'
    torre = (f'<g transform="translate({tx} {ty}) scale({esc})"><path d="M-15 24L-26 210H26L15 24Z" fill="#070B1B"/><path d="M-19 96H19M-23 158H23" stroke="{INDIGO}" stroke-width="5"/>'
             f'<path d="M-24 24H24V17H-24Z" fill="#070B1B"/><rect x="-14" y="-15" width="28" height="32" fill="{ORO}" class="faro"/><path d="M-14 -15V17M0 -15V17M14 -15V17" stroke="#070B1B" stroke-width="3"/><path d="M-22 -15L0 -38L22 -15Z" fill="#070B1B"/></g>')
    # nombre: cada letra se enciende al pasar la luz
    z, x0 = (92, 44) if movil else (116, 64)
    lineas = [("Alejandro", 150), ("Ojeda", 238)] if movil else [("Alejandro Ojeda", 172)]
    nom, i = "", 0
    for s, y in lineas:
        x = x0
        for ch in s:
            if ch != " ":
                nom += f'<path d="{F[800].letra(ch, x, y, z)}" class="lt" style="animation-delay:{.25+i*.09:.2f}s,{2.4+i*.14:.2f}s"/>'
                i += 1
            x += F[800].ancho(ch, z)
    frases = ["Construyo productos full-stack", "Detecto phishing con Vigía IESS", "Creo mundos 3D para aprender", "Conecto sistemas distribuidos", "Hago marketing en Sweet and Waffles"]
    zf, yf = (30, 296) if movil else (35, 232)
    fr, css, n, dur = "", "", len(frases), 20
    for k, s in enumerate(frases):
        aw = F[500].ancho(s, zf) + 8
        fr += (f'<g class="fr" style="animation-delay:{k*dur/n - (0 if k else 0)}s"><clipPath id="c{k}"><rect x="{x0}" y="{yf-40}" width="{aw:.0f}" height="54" class="tp" style="animation-delay:{k*dur/n}s"/></clipPath>'
               f'<g clip-path="url(#c{k})">{T(s, x0, yf, zf, "#FFE3A1")}</g></g>')
    tele, ct = teleferico(-30, suelo + 8, vx - (60 if movil else 90), suelo - (118 if movil else 78))
    css = (LZ + ct + ".es{animation:es 6s ease-in-out infinite}@keyframes es{50%{opacity:.15}}"
        f".lt{{fill:{NIEVE};animation:entra .9s cubic-bezier(.2,.8,.2,1) both,brilla 9s ease-in-out infinite}}"
        "@keyframes entra{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}"
        f"@keyframes brilla{{0%,14%,100%{{fill:{NIEVE}}}6%{{fill:{ORO}}}}}"
        f".fr{{opacity:0;animation:fr {dur}s linear infinite}}@keyframes fr{{0%,{100/n-.6:.1f}%{{opacity:1}}{100/n:.1f}%,100%{{opacity:0}}}}"
        f".tp{{transform-box:fill-box;transform-origin:left;animation:tp {dur}s steps(60) infinite}}@keyframes tp{{0%{{transform:scaleX(0)}}7%,18%{{transform:scaleX(1)}}19.8%,100%{{transform:scaleX(0)}}}}"
        ".haz{animation:haz 11s ease-in-out infinite alternate}@keyframes haz{from{transform:rotate(-7deg)}to{transform:rotate(38deg)}}"
        ".faro{animation:faro 2.8s ease-in-out infinite}@keyframes faro{50%{opacity:.55}}"
        ".fugaz{opacity:0;animation:fugaz 8s ease-in infinite}@keyframes fugaz{0%,70%{opacity:0;transform:none}73%{opacity:1}80%,100%{opacity:0;transform:translate(-330px,150px)}}"
        ".niebla{animation:niebla 24s ease-in-out infinite alternate}@keyframes niebla{to{transform:translateX(130px)}}")
    defs = (f'<linearGradient id="cielo" x2="0" y2="1"><stop stop-color="{NOCHE}"/><stop offset=".62" stop-color="{INDIGO}"/><stop offset=".84" stop-color="#6A3C62"/><stop offset="1" stop-color="{BRASA}"/></linearGradient>'
        f'<linearGradient id="haz" x1="1" x2="0"><stop stop-color="{ORO}" stop-opacity=".55"/><stop offset=".5" stop-color="{ORO}" stop-opacity=".1"/><stop offset="1" stop-color="{ORO}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="halo"><stop stop-color="{ORO}" stop-opacity=".8"/><stop offset="1" stop-color="{ORO}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="nb"><stop stop-color="{NIEVE}" stop-opacity="0"/><stop offset=".5" stop-color="{NIEVE}" stop-opacity=".13"/><stop offset="1" stop-color="{NIEVE}" stop-opacity="0"/></linearGradient>')
    fx = w * .62
    cuerpo = (f'<rect width="{w}" height="{h}" fill="url(#cielo)"/>{est}'
        f'<path d="M{fx} 40l70 -32" stroke="{NIEVE}" stroke-width="2.5" stroke-linecap="round" class="mv fugaz"/>'
        f'<path d="{cono}" fill="#2B2F63"/><path d="{nieve}" fill="{NIEVE}" opacity=".9"/>'
        f'<ellipse cx="{w*.4}" cy="{suelo-22}" rx="{w*.42}" ry="16" fill="url(#nb)" class="mv niebla"/>'
        f'<path d="{sierra(w, suelo+4, 62, 95, 8)}" fill="#1A1F49"/>{tele}'
        f'<path d="{sierra(w, suelo+38, 36, 70, 3)}" fill="#10153A"/>{haz}{torre}'
        f'<path d="{sierra(w, suelo+62, 22, 60, 9)}" fill="#0A0E27"/>{luces(w, suelo+42, h-6, 90 if movil else 170, 5)}{nom}{fr}')
    svg(f"banner{'-movil' if movil else ''}.svg", w, h, "Alejandro Ojeda. Noche en Quito con el Cotopaxi, el teleférico y la torre de un vigía", cuerpo, css, defs)

# ---------- Vigía IESS ----------
def vigia(movil):
    w, h = (600, 860) if movil else (1200, 520)
    D = 14
    cw = 540 if movil else 640
    cx, cy, ch = 30, 30, (430 if movil else 460)
    def paso(nombre, a):   # aparece en a%, permanece y se reinicia al final
        return f".{nombre}{{animation:{nombre} {D}s ease-out infinite}}@keyframes {nombre}{{0%,{a}%{{opacity:0;transform:translateY(8px)}}{a+2.5}%,95%{{opacity:1;transform:none}}99%,100%{{opacity:0;transform:none}}}}"
    z = 21 if movil else 25
    y = cy + 48
    ln = 40 if movil else 44
    filas = [("Correo de práctica", SUAVE, 500, None), ("notificaciones9894@iess-servicios-tu2.xyz", NOCHE, 500, ("n0", "")),
             ("Reembolso único por pago en exceso", NOCHE, 800, ("n1", "")), ("", 0, 0, None), ("El sistema registra un saldo a su favor.", "#444C70", 500, None),
             ("Monto aprobado: USD 155,50", "#444C70", 500, None), ("Para validar su identidad, ingrese su", "#444C70", 500, None), ("usuario y contraseña en el portal.", NOCHE, 800, ("n2", ""))]
    carta = f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" fill="#F6F4EC"/>'
    marcas = {"n0": 14, "n1": 22, "n2": 40}
    css = "".join(f".{k}{{transform-box:fill-box;transform-origin:left;animation:{k} {D}s ease-out infinite}}@keyframes {k}{{0%,{a}%{{transform:scaleX(0)}}{a+4}%,95%{{transform:scaleX(1)}}99%,100%{{transform:scaleX(0)}}}}" for k, a in marcas.items())
    for s, col, peso, m in filas:
        if s:
            if m: carta += f'<rect x="{cx+22}" y="{y-z}" width="{F[peso].ancho(s,z)+14:.0f}" height="{z*1.42:.0f}" rx="4" fill="#FFB3A3" class="{m[0]}"/>'
            carta += T(s, cx + 28, y, z, "#6B7397" if col == SUAVE else col, peso); y += ln
        else:
            carta += f'<path d="M{cx+28} {y-20}H{cx+cw-28}" stroke="#D8D4C4" stroke-width="2"/>'; y += 24
    yb = y - 8
    bot = "Abrir portal"
    carta += f'<rect x="{cx+28}" y="{yb-14}" width="{F[800].ancho(bot,z)+44:.0f}" height="46" rx="8" fill="#2D5BD0"/>' + T(bot, cx + 50, yb + 17, z, "#fff", 800)
    carta += (f'<g class="mv esc"><rect x="{cx}" y="{cy-70}" width="{cw}" height="70" fill="url(#lz)"/><rect x="{cx}" y="{cy-2}" width="{cw}" height="4" fill="{ORO}"/></g>')
    css += f".esc{{animation:esc {D}s ease-in-out infinite}}@keyframes esc{{0%,4%{{transform:none;opacity:0}}6%{{opacity:1}}44%{{transform:translateY({ch}px);opacity:1}}47%,100%{{transform:translateY({ch}px);opacity:0}}}}"
    ind = [("Remitente no oficial", 16), ("Premio o reembolso inesperado", 24), ("Enlace a dominio no oficial", 30), ("Enlace acortado u oculto", 35), ("Solicita credenciales", 42), ("Solicita pago o transferencia", 47)]
    ix, iy, iz, paso_y = (36, 512, 25, 40) if movil else (716, 118, 26, 47)
    der = T("Indicios encontrados", ix, iy - (0 if movil else 44), 25 if movil else 28, SUAVE)
    if movil: iy += 46
    for k, (s, a) in enumerate(ind):
        yy = iy + k * paso_y
        css += paso(f"i{k}", a)
        der += f'<g class="i{k}"><path d="M{ix+10} {yy-20}l12 21h-24z" fill="{ALERTA}"/><path d="M{ix+10} {yy-13}v7M{ix+10} {yy-3.4}v1.4" stroke="{NOCHE}" stroke-width="2.6"/>{T(s, ix+36, yy, iz)}</g>'
    vy = iy + 6 * paso_y - 4
    css += f".vd{{transform-box:fill-box;transform-origin:center;animation:vd {D}s cubic-bezier(.2,1.4,.4,1) infinite}}@keyframes vd{{0%,53%{{opacity:0;transform:scale(1.35)}}56%,95%{{opacity:1;transform:none}}99%,100%{{opacity:0;transform:none}}}}"
    vw = 528 if movil else 448
    der += f'<g class="vd"><rect x="{ix}" y="{vy-10}" width="{vw}" height="{64 if movil else 74}" rx="10" fill="{ALERTA}"/>{T("Sí es phishing", ix+vw/2, vy+(34 if movil else 40), 36 if movil else 42, NOCHE, 800, "m")}</g>'
    defs = f'<linearGradient id="lz" x2="0" y2="1"><stop stop-color="{ORO}" stop-opacity="0"/><stop offset="1" stop-color="{ORO}" stop-opacity=".45"/></linearGradient><clipPath id="hoja"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14"/></clipPath>'
    svg(f"vigia{'-movil' if movil else ''}.svg", w, h, "Vigía IESS revisa un correo de práctica, señala seis indicios y concluye que es phishing", f'<rect width="{w}" height="{h}" fill="{NOCHE}"/><g clip-path="url(#hoja)">{carta}</g>{der}', css, defs)

# ---------- Hackatón ----------
def hackaton(movil):
    w, h = (600, 500) if movil else (1200, 300)
    D = 11
    x0 = 40 if movil else 56
    izq = T("Top 2 del Reto 1", x0, 92 if movil else 128, 66 if movil else 74, ORO, 800, extra='class="oro"')
    izq += T("Hackatón Código Confianza 2026", x0, 140 if movil else 182, 30 if movil else 31) + T("IESS, Quito", x0, 178 if movil else 222, 26 if movil else 27, SUAVE)
    # 11 equipos en 3 etapas: siguen 6 y destacan los 2 del Reto 1
    ox, oy, dx = (50, 330, 50) if movil else (720, 150, 42)
    fin, top = {1, 3, 4, 6, 8, 9}, {4, 6}
    der, r = "", 17 if movil else 15
    for i in range(11):
        cl = "tp2" if i in top else "fn" if i in fin else "no"
        x = ox + i * dx
        der += f'<g class="{cl}"><path d="M{x-r} {oy+46}V{oy-6}A{r} {r} 0 0 1 {x+r} {oy-6}V{oy+46}Z" fill="{ORO}"/><path d="M{x} {oy-20}V{oy+46}M{x-r} {oy+10}H{x+r}" stroke="{NOCHE}" stroke-width="3"/></g>'
    cxm, yt = ox + 5 * dx, oy + (108 if movil else 100)
    for k, s in enumerate(("Compitieron 11 equipos", "Seis llegaron a la final", "LOS-J quedó entre los dos del Reto 1")):
        der += T(s, cxm, yt, 27, NIEVE, 500, "m", f'class="e{k}"')
    css = (f".no{{animation:no {D}s infinite}}@keyframes no{{0%,24%{{opacity:1}}30%,95%{{opacity:.13}}100%{{opacity:1}}}}"
        f".fn{{animation:fn {D}s infinite}}@keyframes fn{{0%,54%{{opacity:1}}60%,95%{{opacity:.3}}100%{{opacity:1}}}}"
        f".tp2{{transform-box:fill-box;transform-origin:bottom;animation:tp2 {D}s ease-in-out infinite}}@keyframes tp2{{0%,56%{{transform:none}}62%,94%{{transform:scale(1.3)}}100%{{transform:none}}}}"
        f".e0,.e1,.e2{{animation:{D}s infinite}}.e0{{animation-name:e0}}.e1{{animation-name:e1}}.e2{{animation-name:e2}}"
        "@keyframes e0{0%,24%{opacity:1}28%,97%{opacity:0}100%{opacity:1}}@keyframes e1{0%,28%{opacity:0}32%,54%{opacity:1}58%,100%{opacity:0}}@keyframes e2{0%,58%{opacity:0}62%,94%{opacity:1}97%,100%{opacity:0}}"
        f".oro{{animation:oro 5s ease-in-out infinite}}@keyframes oro{{50%{{fill:#FFE7A8}}}}" + LZ)
    svg(f"hackaton{'-movil' if movil else ''}.svg", w, h, "Top 2 del Reto 1 en la Hackatón Código Confianza 2026 del IESS: de 11 equipos, seis finalistas y dos por reto",
        f'<rect width="{w}" height="{h}" fill="url(#f)"/>{izq}{der}', css, f'<linearGradient id="f" x2="1" y2="1"><stop stop-color="{NOCHE}"/><stop offset="1" stop-color="{INDIGO}"/></linearGradient>')

# ---------- Escenas de proyectos (centro 600 px visible en móvil) ----------
def escena(nombre, titulo, fondo, cuerpo, css):
    for movil in (False, True):
        w = 600 if movil else 1200
        dentro = f'<rect width="{w}" height="240" fill="{fondo}"/>' + (f'<g transform="translate(-300 0)">{cuerpo}</g>' if movil else cuerpo)
        svg(f"{nombre}{'-movil' if movil else ''}.svg", w, 240, titulo, dentro, css)

def folio():
    r = random.Random(2); est = ""
    for lado in (range(24, 400, 1), range(800, 1176, 1)):
        x = lado.start
        while x < lado.stop - 30:
            a, al = r.randint(16, 38), r.randint(92, 168)
            est += f'<rect x="{x}" y="{204-al}" width="{a}" height="{al}" rx="2" fill="{r.choice(("#8C3B2E","#C98B3A","#2F5D50","#E3C98F","#4A3B6B","#B65A3A"))}" class="lb" style="animation-delay:-{r.random()*6:.1f}s"/>'; x += a + 3
    hojas = "".join(f'<path d="M600 92Q650 70 712 84V184Q650 170 600 192Z" fill="{c}" stroke="#CDBB94" class="hj" style="animation-delay:{k*1.5}s"/>' for k, c in enumerate(("#FFF9E8", "#FBF1D8", "#FFF9E8", "#FBF1D8")))
    txt = "".join(f'<path d="M{a} {y+(6 if a<600 else 0)}q42 -10 {b} -2" stroke="#B9A77C" stroke-width="3" fill="none"/>' for y in (108, 124, 140, 156) for a, b in ((504, 80), (618, 78)))
    c = f'{est}<path d="M24 206H400M800 206H1176" stroke="#5B2F1E" stroke-width="6"/><path d="M600 100Q546 74 480 90V200Q546 184 600 206Q654 184 720 200V90Q654 74 600 100Z" fill="#7A2E22"/><path d="M600 92Q550 70 488 84V184Q550 170 600 192Q650 170 712 184V84Q650 70 600 92Z" fill="#FFF9E8"/>{txt}{hojas}'
    escena("folio", "Un libro abierto pasa sus páginas entre dos estantes", "#2A1512", c, ".hj{transform-origin:600px 140px;animation:hj 6s ease-in-out infinite}@keyframes hj{0%{transform:scaleX(1);opacity:1}40%{transform:scaleX(-1);opacity:1}46%,94%{transform:scaleX(-1);opacity:0}95%{transform:scaleX(1);opacity:0}100%{transform:scaleX(1);opacity:1}}.lb{transform-box:fill-box;transform-origin:bottom;animation:lb 6s ease-in-out infinite}@keyframes lb{50%{transform:scaleY(.95)}}")

def geokipu():
    calles = "".join(f'<path d="M{x} -10L{x+70} 250" stroke="#2C6A66" stroke-width="{g}"/>' for x, g in zip(range(-60, 1200, 78), (4, 9, 4, 4, 9, 4, 4) * 3)) + "".join(f'<path d="M-10 {y}L1210 {y-34}" stroke="#2C6A66" stroke-width="{g}"/>' for y, g in ((48, 4), (108, 10), (166, 4), (226, 9)))
    ruta = "M330 205L352 162L520 157L505 98L690 92L712 150L858 145L835 62"
    pin = lambda x, y, c, d: f'<g transform="translate({x} {y})"><ellipse ry="7" rx="16" fill="none" stroke="{c}" stroke-width="3" class="on" style="animation-delay:-{d}s"/><g class="pn" style="animation-delay:-{d}s"><path d="M0 0C-6 -14 -19 -23 -19 -38A19 19 0 0 1 19 -38C19 -23 6 -14 0 0Z" fill="{c}"/><circle cy="-38" r="7.5" fill="#0E3230"/></g></g>'
    c = f'{calles}<path d="{ruta}" stroke="#4FA29B" stroke-width="13" fill="none" stroke-linejoin="round"/><path d="{ruta}" pathLength="100" stroke="{ORO}" stroke-width="6" fill="none" stroke-linejoin="round" stroke-linecap="round" class="rt"/>{pin(352,162,"#FF8A5C",0)}{pin(600,95,ORO,1)}{pin(835,66,"#8FE3C8",2)}'
    escena("geokipu", "Un mapa de Quito traza la ruta entre tres personas", "#0E3230", c, ".rt{stroke-dasharray:100;animation:rt 7s ease-in-out infinite}@keyframes rt{0%{stroke-dashoffset:100}60%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}.pn{animation:pn 3s ease-in-out infinite}@keyframes pn{50%{transform:translateY(-9px)}}.on{transform-box:fill-box;transform-origin:center;animation:on 3s ease-out infinite}@keyframes on{from{transform:scale(.3);opacity:1}to{transform:scale(2.3);opacity:0}}")

def educosmos():
    r = random.Random(6)
    est = "".join(f'<circle cx="{r.random()*1200:.0f}" cy="{r.random()*240:.0f}" r="{r.choice((.8,1.2,1.8))}" fill="{NIEVE}" class="es" style="animation-delay:-{r.random()*5:.1f}s"/>' for _ in range(110))
    planetas = [(95, 8, "#C9B29B", 7), (150, 12, "#E8A35C", 11), (210, 13, "#5DA9E9", 16), (268, 10, "#E0603F", 22), (390, 25, "#D9B48A", 34), (520, 19, "#E9D28F", 46)]
    c = est + f'<circle cx="600" cy="120" r="88" fill="{BRASA}" opacity=".25" class="sol"/><circle cx="600" cy="120" r="50" fill="{ORO}"/>'
    for k, (a, t, col, d) in enumerate(planetas):
        b = a * .2
        camino = f"M{600-a} 120A{a} {b:.0f} 0 1 0 {600+a} 120A{a} {b:.0f} 0 1 0 {600-a} 120"
        aro = f'<ellipse rx="33" ry="8" fill="none" stroke="#CBB277" stroke-width="4" transform="rotate(-14)"/>' if a == 520 else ""
        c += f'<path d="{camino}" stroke="{NIEVE}" stroke-opacity=".2" fill="none"/><g class="mv" style="offset-path:path(\'{camino}\');offset-rotate:0deg;animation:orb {d}s linear infinite;animation-delay:-{d*(.12, .55, .83, .3, .68, .95)[k]:.1f}s;offset-distance:{(a * 7) % 100}%"><circle r="{t}" fill="{col}"/>{aro}</g>'
    escena("educosmos", "Seis planetas giran alrededor del Sol", "#0B0B26", c, ".es{animation:es 5s ease-in-out infinite}@keyframes es{50%{opacity:.15}}.sol{transform-origin:600px 120px;animation:sol 4s ease-in-out infinite}@keyframes sol{50%{transform:scale(1.18);opacity:.12}}@keyframes orb{from{offset-distance:0%}to{offset-distance:100%}}")

def museo():
    c = '<path d="M0 206H1200V240H0Z" fill="#3A2430"/>'
    for k, x in enumerate(range(0, 1200, 180)):
        c += (f'<path d="M{x} 206V112A60 60 0 0 1 {x+120} 112V206Z" fill="#6E3F46"/><path d="M{x+60} 40L{x+8} 206H{x+112}Z" fill="{ORO}" class="fo" style="animation-delay:{k*.7:.1f}s"/>'
              f'<path d="M{x+42} 206V190H{x+78}V206Z" fill="#E9D8C3"/><path d="M{x+44} 190Q{x+46} 160 {x+53} 157V150A10 11 0 1 1 {x+67} 150V157Q{x+74} 160 {x+76} 190Z" fill="#F6E9D6"/><path d="M{x-30} 60V206" stroke="#8A555A" stroke-width="26"/>')
    c += '<path d="M1170 60V206" stroke="#8A555A" stroke-width="26"/>'
    escena("museo", "La luz recorre una galería de bustos de cera", "#4B2A35", c, ".fo{opacity:.12;animation:fo 5.6s ease-in-out infinite}@keyframes fo{0%,45%,100%{opacity:.1}18%{opacity:.62}}")

def waffles():
    c = ""
    for k, x in enumerate((90, 330, 530, 730, 970)):
        m = x in (530,)
        cx = x + 70
        g = f'<rect x="{x}" y="66" width="140" height="140" rx="26" fill="#C97B2C"/>' + "".join(f'<rect x="{x+14+i*39}" y="{80+j*39}" width="32" height="32" rx="6" fill="#A55C1B"/>' for i in range(3) for j in range(3))
        g += f'<g class="mi" style="animation-delay:-{k*1.1:.1f}s"><path d="M{x+4} 82Q{cx} 48 {x+136} 82V104Q{x+126} 126 {x+116} 104Q{x+106} 92 {x+96} 118V146Q{x+86} 166 {x+76} 146V116Q{x+64} 96 {x+52} 118Q{x+42} 134 {x+32} 112Q{x+18} 92 {x+4} 104Z" fill="#7A2E12"/></g>'
        g += f'<circle cx="{cx}" cy="58" r="17" fill="#E8394B"/><path d="M{cx} 42q4 -16 18 -18" stroke="#4C8A3F" stroke-width="4" fill="none"/>'
        c += f'<g class="wf" style="animation-delay:-{k*.55:.1f}s">{g}</g>'
    r = random.Random(3)
    ch = "".join(f'<rect x="{r.random()*1200:.0f}" y="-14" width="5" height="15" rx="2.5" fill="{r.choice(("#E8394B","#FFF4D6","#7A2E12","#58A89B"))}" class="mv gr" style="animation-delay:-{r.random()*7:.1f}s"/>' for _ in range(46))
    escena("waffles", "Waffles con miel y una lluvia de grageas", "#F5B9A8", ch + c, ".wf{animation:wf 3.2s ease-in-out infinite}@keyframes wf{50%{transform:translateY(-8px)}}.mi{transform-box:fill-box;transform-origin:top;animation:mi 5s ease-in-out infinite}@keyframes mi{0%,100%{transform:scaleY(.78)}50%{transform:scaleY(1.08)}}.gr{animation:gr 7s linear infinite}@keyframes gr{to{transform:translateY(280px) rotate(8deg)}}")

# ---------- Cierre: amanecer ----------
def amanecer(movil):
    w, h = (600, 260) if movil else (1200, 260)
    s = 190; vx = w * .66
    cono, nieve = volcan(vx, s - 118, s + 30, 210)
    tele, ct = teleferico(-30, s + 14, vx - 80, s - 48)
    css = ct + ".so{animation:so 14s ease-in-out infinite alternate}@keyframes so{from{transform:translateY(74px)}to{transform:none}}.ra{transform-box:fill-box;transform-origin:center;animation:ra 5s ease-in-out infinite}@keyframes ra{50%{opacity:.35}}.av{animation:av 22s linear infinite}@keyframes av{from{transform:translateX(-120px)}to{transform:translateX(" + str(w+140) + "px)}}"
    aves = "".join(f'<path d="M{x} {y}q7 -8 13 0q6 -8 13 0" stroke="#4A2C55" stroke-width="2.6" fill="none"/>' for x, y in ((0, 52), (34, 40), (62, 58), (92, 46)))
    sx = w * .36
    c = (f'<rect width="{w}" height="{h}" fill="url(#c)"/><g class="so"><circle cx="{sx}" cy="104" r="120" fill="url(#h)" class="ra"/><circle cx="{sx}" cy="104" r="40" fill="#FFF1C4"/></g><g class="mv av">{aves}</g>'
         f'<path d="{cono}" fill="#8A5377"/><path d="{nieve}" fill="#FFF6EC"/><path d="{sierra(w, s+8, 46, 95, 8)}" fill="#6B3F68"/>{tele}<path d="{sierra(w, s+42, 28, 70, 3)}" fill="#45294F"/>')
    svg(f"amanecer{'-movil' if movil else ''}.svg", w, h, "Amanece en Quito junto al Cotopaxi y el teleférico", c, css, f'<linearGradient id="c" x2="0" y2="1"><stop stop-color="#5B5FA8"/><stop offset=".45" stop-color="#E88E7D"/><stop offset=".8" stop-color="#FFD08A"/></linearGradient><radialGradient id="h"><stop stop-color="#FFE9A8" stop-opacity=".95"/><stop offset="1" stop-color="#FFE9A8" stop-opacity="0"/></radialGradient>')

for m in (False, True):
    banner(m); vigia(m); hackaton(m); amanecer(m)
folio(); geokipu(); educosmos(); museo(); waffles()
