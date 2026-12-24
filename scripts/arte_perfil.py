"""Genera las ilustraciones animadas del README (assets/arte/*.svg).

Uso:
    pip install fonttools
    python scripts/arte_perfil.py

El texto se convierte en trazos para que se vea igual en cualquier dispositivo.
Cada pieza sale en dos tamaños: escritorio (1200 px) y móvil (600 px).
Con "reducir movimiento" activado solo se detienen los desplazamientos grandes (.mv).
"""
import math, pathlib, random
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SRC = pathlib.Path(__file__).resolve().parent / "fuentes"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "arte"
OUT.mkdir(parents=True, exist_ok=True)
NOCHE, INDIGO, BRASA, ORO, NIEVE, ALERTA, OK = "#0A0F24", "#1C2554", "#D9713C", "#F2C14E", "#EEF2FF", "#FF7A66", "#7FD6A4"
SUAVE = "#A9B4DC"

class Fuente:
    def __init__(self, archivo):
        self.f = TTFont(SRC / f"{archivo}-normal.woff")
        self.g, self.c, self.h = self.f.getGlyphSet(), self.f.getBestCmap(), self.f["hmtx"]
        self.u = self.f["head"].unitsPerEm
    def ancho(self, s, z): return sum(self.h[self.c[ord(ch)]][0] for ch in s) * z / self.u
    def letra(self, ch, x, y, z):
        p = SVGPathPen(self.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        e = z / self.u
        self.g[self.c[ord(ch)]].draw(TransformPen(p, (e, 0, 0, -e, x, y)))
        return p.getCommands()
F = {500: Fuente("bricolage-grotesque-latin-500"), 800: Fuente("bricolage-grotesque-latin-800"), "mono": Fuente("jetbrains-mono-latin-500")}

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
VERDE, CIAN = "#7FD6A4", "#6FC8F0"
CODIGO = [  # (sangría, [(texto, color)])
    (0, [("correo", NIEVE), (" = ", SUAVE), ("leer", CIAN), ("(", SUAVE), ('"P01.eml"', VERDE), (")", SUAVE)]),
    (0, [("indicios", NIEVE), (" = ", SUAVE), ("analizar", CIAN), ("(correo)", SUAVE)]),
    (0, [("if ", ORO), ("indicios", NIEVE), (":", SUAVE)]),
    (4, [("avisar", CIAN), ("(indicios)", SUAVE)]),
    None,
    (0, [("> python vigia.py", SUAVE)]),
    (0, [("6 indicios: es phishing", ALERTA)]),
]

def ventana(x, y, w, h, z, alto, dur):
    """Editor donde el programa se escribe línea a línea y al final se ejecuta."""
    o = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#0B1230" stroke="#3B4A8C" stroke-width="1.5"/>'
         f'<path d="M{x} {y+34}H{x+w}" stroke="#3B4A8C"/>' + "".join(f'<circle cx="{x+20+k*18}" cy="{y+17}" r="5" fill="{c}"/>' for k, c in enumerate((ALERTA, ORO, VERDE)))
         + T("vigia.py", x + w - 16, y + 23, z * .86, SUAVE, "mono", "f"))
    css, cw, yy, t = "", F["mono"].ancho("0", z), y + 34 + alto, 3
    for k, fila in enumerate(CODIGO):
        if fila is None:
            o += f'<path d="M{x+16} {yy-alto*.35:.0f}H{x+w-16}" stroke="#26346F"/>'; yy += alto * .7; t += 3; continue
        n = fila[0]; xx = x + 18 + n * cw; largo = sum(len(a) for a, _ in fila[1])
        g = ""
        for a, c in fila[1]:
            g += T(a, xx, yy, z, c, "mono"); xx += len(a) * cw
        f = t + largo * .34
        css += f"@keyframes k{k}{{0%,{t:.1f}%{{transform:scaleX(0)}}{f:.1f}%,96%{{transform:scaleX(1)}}96.1%,100%{{transform:scaleX(0)}}}}.k{k}{{transform-box:fill-box;transform-origin:left;animation:k{k} {dur}s steps({largo}) infinite}}"
        o += f'<clipPath id="k{k}"><rect x="{x+18+n*cw:.1f}" y="{yy-z:.1f}" width="{largo*cw:.1f}" height="{z*1.45:.1f}" class="k{k}"/></clipPath><g clip-path="url(#k{k})">{g}</g>'
        t = f + 2.5; yy += alto
    o += f'<rect x="{x+18+23*cw+5:.0f}" y="{yy-alto-z*.82:.0f}" width="{cw:.0f}" height="{z:.0f}" fill="{ORO}" class="cur"/>'
    return o, css + ".cur{animation:cur 1.1s steps(2,jump-none) infinite}@keyframes cur{to{opacity:0}}"

def rack(x, y, w, n, sem):
    r = random.Random(sem); h = n * 27 + 14
    o = f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" rx="6" fill="#070C22" stroke="#4A5BA8" stroke-width="2"/>'
    for k in range(n):
        yy = y - h + 9 + k * 27
        o += f'<rect x="{x+7}" y="{yy}" width="{w-14}" height="21" rx="3" fill="#18235A"/><path d="M{x+w-38} {yy+7}h24M{x+w-38} {yy+14}h24" stroke="#4A5BA8" stroke-width="2.5"/>'
        for m in range(3):
            o += f'<circle cx="{x+18+m*12}" cy="{yy+10.5}" r="3.4" fill="{r.choice((VERDE, VERDE, ORO, CIAN))}" class="led" style="animation-delay:-{r.random()*3:.2f}s;animation-duration:{.9+r.random()*1.9:.2f}s"/>'
    return o

def chip(cx, cy, l):
    m = l / 2; pin = ""
    for k in range(5):
        d = -m + l * (k + .5) / 5
        pin += f"M{cx+d:.0f} {cy-m-11}V{cy-m}M{cx+d:.0f} {cy+m}V{cy+m+11}M{cx-m-11} {cy+d:.0f}H{cx-m}M{cx+m} {cy+d:.0f}H{cx+m+11}"
    q = m * .5
    return (f'<circle cx="{cx}" cy="{cy}" r="{l*1.15:.0f}" fill="url(#halo)" class="lat"/><path d="{pin}" stroke="{ORO}" stroke-width="5"/><rect x="{cx-m}" y="{cy-m}" width="{l}" height="{l}" rx="9" fill="#141C48" stroke="{ORO}" stroke-width="3"/>'
            f'<rect x="{cx-m*.62:.0f}" y="{cy-m*.62:.0f}" width="{l*.62:.0f}" height="{l*.62:.0f}" rx="5" fill="{ORO}" class="nuc"/>'
            f'<path d="M{cx-q*.5} {cy-q*.62}l{-q*.55} {q*.62}l{q*.55} {q*.62}M{cx+q*.5} {cy-q*.62}l{q*.55} {q*.62}l{-q*.55} {q*.62}" fill="none" stroke="{NOCHE}" stroke-width="{l*.05:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')

def base_datos(cx, y, r, n):
    e, a = r * .3, 25; o = ""
    for k in range(n):
        yy = y - k * a
        o += (f'<path d="M{cx-r} {yy-a+4}V{yy}A{r} {e:.0f} 0 0 0 {cx+r} {yy}V{yy-a+4}Z" fill="#18235A" stroke="{CIAN}" stroke-width="2"/>'
              f'<ellipse cx="{cx}" cy="{yy-a+4}" rx="{r}" ry="{e:.0f}" fill="#22307A" stroke="{CIAN}" stroke-width="2"/><circle cx="{cx+r-14}" cy="{yy+1}" r="3.4" fill="{VERDE}" class="led" style="animation-delay:-{k*.5}s"/>')
    return o

def malla(cx, cima, base, ancho, filas=9, cols=22):
    """Cotopaxi como malla de alambre, con una onda de luz que lo sube."""
    def y(u, v): return base - (base - cima) * (max(0, 1 - abs(u)) ** 1.5) * (1 - v * .82) + v * 34 + 3 * math.sin(u * 17 + v * 9)
    o = ""
    for k in range(filas):
        v = k / (filas - 1)
        d = "L".join(f"{cx+(i/cols*2-1)*ancho*(1+v*.28):.0f} {y(i/cols*2-1, v):.0f}" for i in range(cols + 1))
        o += f'<path d="M{d}" class="ml" style="animation-delay:-{(filas-k)*.45:.2f}s"/>'
    for i in range(cols + 1):
        u = i / cols * 2 - 1
        d = "L".join(f"{cx+u*ancho*(1+k/(filas-1)*.28):.0f} {y(u, k/(filas-1)):.0f}" for k in range(filas))
        o += f'<path d="M{d}" stroke-opacity=".3"/>'
    return f'<g fill="none" stroke="#7C8FE8" stroke-width="1.3">{o}</g>'

def banner(movil):
    w, h = (600, 860) if movil else (1200, 500)
    r = random.Random(4); z, x0 = (92, 40) if movil else (92, 56)
    lineas = [("Alejandro", 122), ("Ojeda", 208)] if movil else [("Alejandro Ojeda", 138)]
    nom, i = "", 0
    for s, y in lineas:
        x = x0
        for ch in s:
            if ch != " ":
                nom += f'<path d="{F[800].letra(ch, x, y, z)}" class="lt" style="animation-delay:{.25+i*.09:.2f}s,{2.4+i*.14:.2f}s"/>'; i += 1
            x += F[800].ancho(ch, z)
    frases = ["Construyo productos full-stack", "Detecto phishing con Vigía IESS", "Creo mundos 3D para aprender", "Conecto sistemas distribuidos", "Hago marketing en Sweet and Waffles"]
    zf, yf = (30, 262) if movil else (33, 194)
    fr, n, dur = "", len(frases), 20
    for k, s in enumerate(frases):
        fr += (f'<g class="fr" style="animation-delay:{k*dur/n}s"><clipPath id="c{k}"><rect x="{x0}" y="{yf-40}" width="{F[500].ancho(s, zf)+8:.0f}" height="54" class="tp" style="animation-delay:{k*dur/n}s"/></clipPath>'
               f'<g clip-path="url(#c{k})">{T(s, x0, yf, zf, "#FFE3A1")}</g></g>')
    ed, ce = ventana(40, 304, 520, 270, 23, 32, 16) if movil else ventana(822, 40, 338, 224, 17.5, 25, 16)
    # placa: servidores, procesador y base de datos unidos por pistas con datos viajando
    if movil:
        sue = 822; cx, cy, l = 300, 722, 92
        piezas = rack(36, sue, 120, 6, 2) + base_datos(504, sue - 14, 52, 4)
        pistas = ["M156 672H206L226 692H242", "M156 722H242", "M156 790H196L226 752H242", "M358 692H392L412 712H452", "M358 722H400L420 742H452", "M358 752H384L412 782H452"]
        sueltas = ["M300 664V628L320 608V590", "M282 664V640L262 620V590", "M318 780V808L338 828V870", "M282 780V812L262 832V870"]
        mal = malla(300, 420, 640, 330)
    else:
        sue = 462; cx, cy, l = 600, 372, 104
        piezas = rack(56, sue, 118, 6, 2) + rack(184, sue, 118, 5, 7) + base_datos(918, sue - 14, 54, 5)
        # portátil que recibe el resultado
        piezas += (f'<rect x="1024" y="346" width="132" height="88" rx="8" fill="#0B1230" stroke="#4A5BA8" stroke-width="3"/><path d="M1006 440H1174L1164 456H1016Z" fill="#4A5BA8"/>'
                   + "".join(f'<rect x="{1040+k*21}" y="{420-a}" width="13" height="{a}" rx="2" fill="{c}" class="bar" style="animation-delay:-{k*.4}s"/>' for k, (a, c) in enumerate(((22, CIAN), (38, ORO), (30, VERDE), (54, ORO), (46, CIAN)))))
        pistas = ["M302 346H420L450 332H537", "M302 372H537", "M302 420H400L432 392H537", "M302 446H440L474 412H537", "M663 332H740L772 362H864", "M663 372H752L776 392H864", "M663 412H730L764 440H864", "M972 392H1022"]
        sueltas = ["M580 309V276L560 256V226", "M620 309V286L650 256H720", "M640 309V298L664 276H790", "M560 435V462L540 482V510", "M600 435V510", "M640 435V466L660 486V510"]
        mal = malla(560, 196, 430, 620)
    red = "".join(f'<path d="{d}" stroke="#33438C" stroke-width="3"/>' for d in pistas + sueltas)
    red += "".join(f'<path d="{d}" pathLength="100" stroke="{(ORO, CIAN, VERDE)[k%3]}" stroke-width="3.5" class="dato" style="animation-delay:-{k*.73:.2f}s;animation-duration:{2.6+(k%4)*.5}s"/>' for k, d in enumerate(pistas + sueltas))
    red += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="{NOCHE}" stroke="{ORO}" stroke-width="2.5" class="lat"/>' for x, y in (((320, 590), (262, 590)) if movil else ((560, 226), (720, 256), (790, 276))))
    puntos = "".join(f'<circle cx="{r.random()*w:.0f}" cy="{r.random()*h*.62:.0f}" r="{r.choice((.9,1.3,1.8))}" fill="{NIEVE}" class="es" style="animation-delay:-{r.random()*6:.1f}s"/>' for _ in range(60 if movil else 90))
    css = (ce + ".es{animation:es 6s ease-in-out infinite}@keyframes es{50%{opacity:.12}}"
        f".lt{{fill:{NIEVE};animation:entra .9s cubic-bezier(.2,.8,.2,1) both,brilla 9s ease-in-out infinite}}"
        "@keyframes entra{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}"
        f"@keyframes brilla{{0%,14%,100%{{fill:{NIEVE}}}6%{{fill:{ORO}}}}}"
        f".fr{{opacity:0;animation:fr {dur}s linear infinite}}@keyframes fr{{0%,{100/n-.6:.1f}%{{opacity:1}}{100/n:.1f}%,100%{{opacity:0}}}}"
        f".tp{{transform-box:fill-box;transform-origin:left;animation:tp {dur}s steps(60) infinite}}@keyframes tp{{0%{{transform:scaleX(0)}}7%,18%{{transform:scaleX(1)}}19.8%,100%{{transform:scaleX(0)}}}}"
        ".dato{stroke-dasharray:14 86;stroke-linecap:round;animation:dato 3s linear infinite}@keyframes dato{from{stroke-dashoffset:114}to{stroke-dashoffset:14}}"
        ".led{animation:led 1.6s steps(2,jump-none) infinite}@keyframes led{to{opacity:.18}}"
        ".lat{animation:lat 2.6s ease-in-out infinite}@keyframes lat{50%{opacity:.35}}.nuc{animation:nuc 2.6s ease-in-out infinite}@keyframes nuc{50%{fill:#FFE7A8}}"
        ".ml{stroke-opacity:.28;animation:ml 4.05s linear infinite}@keyframes ml{0%{stroke-opacity:.95;stroke:#F2C14E}30%,100%{stroke-opacity:.28}}"
        ".bar{transform-box:fill-box;transform-origin:bottom;animation:bar 2.4s ease-in-out infinite}@keyframes bar{50%{transform:scaleY(.45)}}")
    defs = (f'<linearGradient id="cielo" x2="0" y2="1"><stop stop-color="{NOCHE}"/><stop offset="1" stop-color="#18225A"/></linearGradient>'
        f'<radialGradient id="halo"><stop stop-color="{ORO}" stop-opacity=".5"/><stop offset="1" stop-color="{ORO}" stop-opacity="0"/></radialGradient>')
    cuerpo = f'<rect width="{w}" height="{h}" fill="url(#cielo)"/>{puntos}<g opacity=".55">{mal}</g><g fill="none" stroke-linejoin="round">{red}</g>{piezas}{chip(cx, cy, l)}{ed}{nom}{fr}'
    svg(f"banner{'-movil' if movil else ''}.svg", w, h, "Alejandro Ojeda. Un programa se escribe solo mientras los datos viajan entre servidores, un procesador y una base de datos", cuerpo, css, defs)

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

if __name__ == "__main__":
    for m in (False, True):
        banner(m); vigia(m); hackaton(m); amanecer(m)
    folio(); geokipu(); educosmos(); museo(); waffles()
