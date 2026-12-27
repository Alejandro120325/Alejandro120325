"""Dibuja las piezas del README en assets/perfil. Requiere fonttools.

Las imágenes de assets/perfil/capturas salen de los proyectos en funcionamiento:
pantallas, los libros 3D de FOLIO, los planetas de EduCosmos y la mascota de Vigía.
movimiento.json guarda la posición de los libros y las órbitas medidas en la escena 3D.
"""
import json
from galeria import *

DIR = "assets/perfil/"
MOV = json.loads((RAIZ / "scripts" / "movimiento.json").read_text())

def etapas(n, paso, k, id="f", fundido=.8):
    """La capa k (desde 1) se ve en su etapa; la capa 0 queda debajo y siempre está."""
    tot = n * paso; a, z, f = 100 * k / n, 100 * (k + 1) / n, 100 * fundido / tot
    return f".{id}{k}{{opacity:0;animation:{id}{k} {tot}s linear infinite}}@keyframes {id}{k}{{0%,{a-f:.2f}%{{opacity:0}}{a:.2f}%,{z-f if k == n-1 else z:.2f}%{{opacity:1}}" + (f"100%{{opacity:0}}}}" if k == n - 1 else f"{min(z+.01, 100):.2f}%,100%{{opacity:0}}}}")

CIELO = lambda y=".36", r=".7": f'<radialGradient id="luz" cx=".5" cy="{y}" r="{r}"><stop stop-color="{HORIZONTE}"/><stop offset="1" stop-color="{HORIZONTE}" stop-opacity="0"/></radialGradient>'

# ---------- Portada ----------
# Caja de cada pantalla (x, y, ancho, alto) y cuánto se recoge detrás de la central al empezar.
PANTALLAS = (("museo", (-8.7, 75.3, 387.3, 389.3), 330), ("edu", (821.3, 75.3, 387.3, 389.3), -330),
             ("folio", (121.3, 63.3, 402.7, 418.7), 230), ("geo", (676.0, 63.3, 402.7, 418.7), -230), ("vigia", (336.0, 70.0, 528.0, 402.0), 0))
FRASES = ("Construyo productos full-stack", "Detecto phishing con Vigía IESS", "Creo mundos 3D para aprender", "Conecto sistemas distribuidos", "Hago marketing en Sweet and Waffles")

def circuito(cx, w, alto, bajo, alto_total):
    """Pistas simétricas que salen de detrás de las pantallas hacia los bordes."""
    izq = [f"M{cx-60-k*46} {alto}V{alto-26-k*7}L{cx-84-k*46} {alto-50-k*7}V-6" for k in range(4)]
    # Abajo rodean el nombre: salen de las pantallas, van al borde y bajan por el margen.
    for k in range(4 if w > 900 else 3):
        y, x, m = (bajo + k * 15, 300 + k * 44, 26 + k * 24) if w > 900 else (bajo + k * 13, 96 + k * 30, 12 + k * 11)
        izq.append(f"M{x} {bajo-60}V{y-10}L{x-10} {y}H{m+14}L{m} {y+14}V{alto_total+6}")
    def espejar(d):
        import re
        d = re.sub(r"([ML])([-\d.]+) ", lambda m: f"{m[1]}{2*cx-float(m[2]):g} ", d)
        return re.sub(r"H([-\d.]+)", lambda m: f"H{2*cx-float(m[1]):g}", d)
    return [c for d in izq for c in (d, espejar(d))]

def maquina(cx, y, z, paso=3.6):
    """Frases que se escriben letra a letra, una tras otra."""
    n, tot = len(FRASES), len(FRASES) * paso; o = defs = css = ""
    for k, s in enumerate(FRASES):
        an, m = ancho(s, z, "c"), len(s); x = cx - an / 2; i = 100 * k / n; e, f = i + 100 * 1.5 / tot, i + 100 * (paso - .35) / tot; z2 = 100 * (k + 1) / n
        defs += f'<clipPath id="m{k}"><rect x="{x-2:.1f}" y="{y-z*1.1:.1f}" width="{an+4:.1f}" height="{z*1.6:.1f}" class="t{k}"/></clipPath>'
        o += f'<g class="v{k}"><g clip-path="url(#m{k})">{T(s, x, y, z, ACENTO, "c")}</g>{T(">", x - z * 1.1, y, z, TRAZO, "t")}<rect x="{x+3:.1f}" y="{y-z*.86:.1f}" width="{z*.09:.1f}" height="{z*1.12:.1f}" fill="{TEXTO}" class="u{k}"/></g>'
        css += (f".t{k}{{transform-box:fill-box;animation:t{k} {tot}s infinite}}@keyframes t{k}{{0%,{i:.2f}%{{transform:scaleX(0);animation-timing-function:steps({m})}}{e:.2f}%,100%{{transform:none}}}}"
                f".u{k}{{animation:u{k} {tot}s infinite}}@keyframes u{k}{{0%,{i:.2f}%{{transform:none;animation-timing-function:steps({m})}}{e:.2f}%,100%{{transform:translateX({an:.1f}px)}}}}"
                f".v{k}{{{'' if k == 0 else 'opacity:0;'}animation:v{k} {tot}s step-end infinite}}@keyframes v{k}{{0%{{opacity:{1 if k == 0 else 0}}}" + ("" if k == 0 else f"{i:.2f}%{{opacity:1}}") + f"{min(f, z2):.2f}%{{opacity:0}}}}")
    return o, defs, css

def portada(movil):
    w, h = (600, 690) if movil else (1200, 720); cx = w / 2
    o = fondo(w, h, FONDO) + f'<rect width="{w}" height="{h}" fill="url(#luz)" class="luz"/>'
    c, css = pistas(circuito(cx, w, 120, 350 if movil else 478, h), 6); o += c
    g = "".join(f'<g class="p{abs(d)} {"i" if d > 0 else "d"} mv"><g class="fl" style="animation-delay:-{k*1.7:.1f}s">{imagen("portada-" + n, *caja)}</g></g>' for k, (n, caja, d) in enumerate(PANTALLAS[:4]))
    x, y, a, _ = PANTALLAS[4][1]
    g += imagen("portada-vigia", *PANTALLAS[4][1]) + f'<g clip-path="url(#central)">{imagen("vigia-2-movil", x, y, a, 297, """class="f1" """)}{imagen("vigia-3-movil", x, y, a, 297, """class="f2" """)}<path d="M170 60h110l-110 322h-110z" fill="url(#brillo)" class="brillo mv"/></g><rect x="{x}" y="{y}" width="{a}" height="297" rx="10" fill="none" stroke="{ACENTO}" stroke-width="2" pathLength="100" class="borde"/>'
    o += f'<g transform="translate(-132 6) scale(.72)">{g}</g>' if movil else g
    if movil: nombre = [("Jairo Alejandro", 480, 54), ("Ojeda Herrera", 550, 54)]; o += T("Hola, soy", 300, 412, 30, SUAVE, "c", "m"); yf, zf = 628, 24
    else: nombre = [("Jairo Alejandro Ojeda Herrera", 598, 54)]; o += T("Hola, soy", 600, 526, 28, SUAVE, "c", "m"); yf, zf = 664, 26
    for k, (s, y, z) in enumerate(nombre): l, c = descifrar(s, cx, y, z, TEXTO, 14, .15 + k * .5, 2.2, "nl"[k]); o += l; css += c
    o += f'<g mask="url(#paso)" class="mv oro">{"".join(T(s, cx, y, z, ACENTO, "t", "m") for s, y, z in nombre)}</g>'
    m, d2, c2 = maquina(cx, yf, zf); o += m
    defs = (CIELO() + '<linearGradient id="brillo"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="central"><rect x="{x}" y="70" width="{a}" height="297" rx="10"/></clipPath>'
            f'<mask id="paso"><rect x="-260" y="400" width="240" height="220" fill="url(#brillo)" class="ms"/></mask>' + d2)
    css += "".join(f".p{d}.{l}{{animation:p{d}{l} 1.9s cubic-bezier(.2,.75,.2,1) .4s both}}@keyframes p{d}{l}{{from{{transform:translateX({s*d}px)}}}}" for d in (330, 230) for l, s in (("i", 1), ("d", -1)))
    css += (".fl{animation:fl 6.8s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-9px)}}.luz{animation:luz 7s ease-in-out infinite}@keyframes luz{50%{opacity:.62}}"
            ".brillo{animation:brillo 7s ease-in-out 2.4s infinite both}@keyframes brillo{0%{transform:none}26%,100%{transform:translateX(860px)}}"
            ".borde{stroke-dasharray:14 86;animation:borde 6s linear infinite}@keyframes borde{to{stroke-dashoffset:-100}}"
            f".ms{{animation:ms 7s ease-in-out 3s infinite both}}@keyframes ms{{0%{{transform:none}}40%,100%{{transform:translateX({w+520}px)}}}}" + etapas(3, 5, 1) + etapas(3, 5, 2) + c2)
    documento(f"{DIR}portada{'-movil' if movil else ''}.svg", w, h, "Hola, soy Jairo Alejandro Ojeda Herrera", o, css, defs=defs, quieto=".brillo,.oro{display:none}")

def botones():
    for n, s, i in (("github", "GitHub", "github"), ("linkedin", "LinkedIn", "linkedin"), ("correo", "Email", "gmail"), ("instagram", "Instagram", "instagram")):
        x = (320 - ancho(s, 31, "q") - 46) / 2
        o = fondo(320, 88) + f'<rect x="1.5" y="1.5" width="317" height="85" rx="15" fill="none" stroke="{LINEA}" stroke-width="3"/><rect x="1.5" y="1.5" width="317" height="85" rx="15" fill="none" stroke="{ACENTO}" stroke-width="3" pathLength="100" class="b"/>'
        documento(f"{DIR}boton-{n}.svg", 320, 88, s, o + icono(i, x, 28, 32, ACENTO) + T(s, x + 46, 55, 31, TEXTO, "q"), ".b{stroke-dasharray:18 82;animation:b 5s linear infinite}@keyframes b{to{stroke-dashoffset:-100}}", aire=0)

# ---------- Títulos de sección ----------
TITULOS = (("proyectos", "Proyectos"), ("laboratorio", "Laboratorio"), ("experiencia", "Experiencia"), ("tecnologias", "Tecnologías"), ("actividad", "Actividad en GitHub"), ("conectemos", "Conectemos"))

def titulos(movil):
    """Los circuitos de la portada llegan desde los bordes y encienden el título."""
    for n, s in TITULOS:
        sub = n == "laboratorio"          # subsección de Proyectos: más baja y con letra menor
        w, h, z = (600, 92 if sub else 112, 32 if sub else 38) if movil else (1200, 88 if sub else 116, 34 if sub else 46)
        cx, m, an = w / 2, h / 2, ancho(f"<{s}/>", z, "t"); fin = an / 2 + (26 if movil else 44); d = h * .24
        # Distancias desde el centro: una pista directa y dos ramales que se unen a ella.
        ramas = ((fin + 24, -1), (fin + 58, 1)) if movil else ((fin + 90, -1), (fin + 190, 1))
        caminos = []
        for l in (-1, 1):
            X = lambda v: f"{cx + l*v:.1f}"
            caminos += [f"M{X(cx+6)} {m}H{X(fin+9)}"] + [f"M{X(cx+6)} {m+e*d:.1f}H{X(b+d)}L{X(b)} {m}H{X(fin+9)}" for b, e in ramas if b + d < cx]
        o = "".join(f'<path d="{c}"/>' for c in caminos)
        luz = "".join(f'<path d="{c}" pathLength="100" class="tp" style="animation-delay:{(k % (len(caminos)//2))*.22:.2f}s"/>' for k, c in enumerate(caminos))
        nodos = "".join(f'<circle cx="{cx+l*fin:.1f}" cy="{m}" r="7" fill="{FONDO}" stroke="{ACENTO}" stroke-width="3"/><circle cx="{cx+l*fin:.1f}" cy="{m}" r="7" fill="{ACENTO}" class="no"/>' for l in (-1, 1))
        letras, cl = descifrar(s, cx - an / 2 + ancho("<", z, "t"), m + z*.35, z, "currentColor", 12, 1.9, 1.3, ancla="i")
        o = (fondo(w, h, FONDO) + f'<rect width="{w}" height="{h}" fill="url(#luz)"/><g fill="none" stroke="{LINEA}" stroke-width="2">{o}</g><g fill="none" stroke="{ACENTO}" stroke-width="3.2" stroke-linecap="round">{luz}</g>{nodos}'
             f'<g class="ti">{letras}</g>' + T("<", cx - an / 2, m + z*.35, z, TRAZO, "t") + T("/>", cx + an / 2, m + z*.35, z, TRAZO, "t", "f"))
        css = cl + (".tp{stroke-dasharray:12 112;stroke-dashoffset:12;animation:tp 6s ease-in infinite both}@keyframes tp{32%,100%{stroke-dashoffset:-104}}"
               ".no{opacity:0;animation:no 6s infinite}@keyframes no{0%,30%{opacity:0}36%,60%{opacity:1}85%,100%{opacity:0}}"
               f".ti{{color:{TEXTO};animation:ti 6s infinite}}@keyframes ti{{0%,32%{{color:{TEXTO}}}40%,58%{{color:{ACENTO}}}85%,100%{{color:{TEXTO}}}}}")
        documento(f"{DIR}titulo-{n}{'-movil' if movil else ''}.svg", w, h, s, o, css, defs=CIELO(".5", ".5"))

# ---------- Proyectos ----------
CURSOR = f'<path d="M0 0V25L6.5 19 11 29 15.5 27 11.2 17.4H20Z" fill="#fff" stroke="#0B1020" stroke-width="2" stroke-linejoin="round"/>'

def vigia(movil):
    """Un correo de práctica: se carga, se lee y recibe su veredicto."""
    texto = "Revisa correos sospechosos y explica por qué podrían ser phishing, sin que los datos salgan del equipo."
    tec = "Python, Flask, scikit-learn, ONNX Runtime, JavaScript, GitHub Actions"
    w, ih = (600, 330) if movil else (1200, 660); n = "-movil" if movil else ""
    # Escala de la captura (1440 × 792 px) a la tarjeta; en el teléfono se recorta un poco el borde izquierdo.
    e, dx = (600 / 1400, -40 * 600 / 1400) if movil else (1200 / 1440, 0)
    X, Y = lambda v: round(v * e + dx, 1), lambda v: round((v - 12) * e, 1)
    p, cp = tira("pantera", "pa", X(1178), Y(673), round(150 * e, 1), round(140 * e, 1), 36, 3.2)
    o = imagen(f"vigia-1{n}", 0, 0, w, ih) + p
    o += f'<g class="mv cur"><circle r="{26*e:.1f}" fill="none" stroke="{ACENTO}" stroke-width="{5*e:.1f}" class="clic"/><g transform="scale({1.5*e:.2f})">{CURSOR}</g></g>'
    o += f'<g class="f1">{imagen(f"vigia-2{n}", 0, 0, w, ih)}{p}<g class="mv esc"><rect x="{X(131)}" y="{Y(442)-70*e:.1f}" width="{808*e:.1f}" height="{70*e:.1f}" fill="url(#esc)"/><rect x="{X(131)}" y="{Y(442)}" width="{808*e:.1f}" height="{4*e:.1f}" fill="{HORIZONTE}"/></g></g>'
    cx, cy, r = X(243), Y(263), 86 * e
    o += (f'<g class="f2">{imagen(f"vigia-3{n}", 0, 0, w, ih)}<circle cx="{cx}" cy="{cy}" r="{r:.1f}" transform="rotate(-90 {cx} {cy})" fill="none" stroke="#E6E9EF" stroke-width="{15*e:.1f}" pathLength="100" class="aro"/>'
          f'<rect x="{X(116)}" y="{Y(467)}" width="{848*e:.1f}" height="{146*e:.1f}" rx="{12*e:.1f}" fill="none" stroke="#C94A4A" stroke-width="{5*e:.1f}" class="aviso"/></g>')
    bx, by = X(843), Y(577)
    css = (cp + etapas(3, 5.5, 1) + etapas(3, 5.5, 2) +
           f".cur{{animation:cur 16.5s ease-in-out infinite;transform:translate({bx}px,{by}px)}}@keyframes cur{{0%,4%{{transform:translate({X(330)}px,{Y(430)}px)}}18%,100%{{transform:translate({bx}px,{by}px)}}}}"
           ".clic{opacity:0;animation:clic 16.5s ease-out infinite}@keyframes clic{0%,20%{opacity:0;transform:scale(.3)}21%{opacity:1}26%,100%{opacity:0;transform:scale(1.5)}}"
           f".esc{{animation:esc 16.5s ease-in-out infinite}}@keyframes esc{{0%,36%{{transform:none}}50%{{transform:translateY({340*e:.0f}px)}}62%,100%{{transform:none}}}}"
           ".aro{stroke-dasharray:0 0 100 0;animation:aro 16.5s ease-in-out infinite}@keyframes aro{0%,68%{stroke-dasharray:0 0 100 0}80%,100%{stroke-dasharray:0 100 0 0}}"
           ".aviso{opacity:0;animation:aviso 16.5s infinite}@keyframes aviso{0%,80%{opacity:0}83%{opacity:1}86%{opacity:.2}89%,98%{opacity:1}100%{opacity:0}}")
    defs = '<linearGradient id="esc" x2="0" y2="1"><stop stop-color="' + HORIZONTE + '" stop-opacity="0"/><stop offset="1" stop-color="' + HORIZONTE + '" stop-opacity=".4"/></linearGradient>'
    def nombre(*a):
        nonlocal css
        g, c = descifrar(*a, TEXTO, 11, 1.2, 1.3, ancla="i"); css += c; return g
    o = f'<g clip-path="url(#vista)">{o}</g>'; defs += f'<clipPath id="vista"><rect width="{w}" height="{ih}"/></clipPath>'
    if movil:
        h = 774; y = ih + 78; o = fondo(w, h) + o + nombre("Vigía IESS", 36, y, 48)
        ls = parrafo(texto, 29, 528); o += lineas(ls, 36, y + 54, 29); y += 54 + len(ls) * 39.4 + 14
        ls = parrafo(tec, 26, 528); o += lineas(ls, 36, y, 26, SUAVE); y += len(ls) * 35.4 + 40
        o += T("Top 2 del Reto 1", 36, y, 28, ACENTO, "q") + boton("Ver código", 564, y - 40, 27)
    else:
        h = 868
        o = fondo(w, h) + o + nombre("Vigía IESS", 48, ih + 80, 50) + T("Top 2 del Reto 1", 48, ih + 136, 27, ACENTO, "q")
        o += lineas(parrafo(texto, 26, 660), 430, ih + 60, 26) + lineas(parrafo(tec, 23, 500), 430, ih + 142, 23, SUAVE) + boton("Ver código", 1152, ih + 118, 25)
    documento(f"{DIR}vigia{n}.svg", w, h, "Vigía IESS", o, css, defs=defs, quieto=".esc{display:none}")

def escena_folio():
    """Los libros 3D del catálogo flotan y giran; después, el libro del mes."""
    o = imagen("folio-1", 0, 0, 840, 410); css = etapas(2, 9, 1) + ".fb{animation:fb 5s ease-in-out infinite}@keyframes fb{50%{transform:translateY(-14px)}}"
    for k in "1234":
        x, y, a, b = MOV["libros"][k]; t, c = tira(f"libro-{k}", f"l{k}", x, y, a, b, 36, 4.4 + int(k) * .35, True); css += c
        o += f'<g class="fb" style="animation-delay:-{int(k)*1.3:.1f}s">{t}</g>'
    return o + imagen("folio-2", 0, 0, 840, 410, 'class="f1"'), css, ""

def escena_geokipu():
    """Los cinco puntos del mapa emiten su posición y una persona avanza por las calles."""
    e = 840 / 1200; P = lambda x, y: (round((x - 90) * e, 1), round(y * e, 1)); o = imagen("geokipu-1", 0, 0, 840, 410); css = ""
    for k, (x, y, c) in enumerate(((1127, 343, "#12B39B"), (1194, 433, "#1D4ED8"), (1062, 491, "#12B39B"), (980, 543, "#12B39B"))):
        x, y = P(x, y); o += "".join(f'<circle cx="{x}" cy="{y}" r="34" fill="none" stroke="{c}" stroke-width="4" class="on" style="animation-delay:-{k*.7+j*1.5:.1f}s"/>' for j in range(2))
    ruta = "M" + "L".join("%g %g" % P(*q) for q in ((980, 543), (1062, 491), (1127, 343), (1194, 433)))
    o += f'<path d="{ruta}" fill="none" stroke="#1D4ED8" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" pathLength="100" class="ru"/>'
    css = (".on{transform-box:fill-box;transform-origin:center;animation:on 3s ease-out infinite}@keyframes on{0%{transform:scale(.35);opacity:1}100%{transform:scale(1.15);opacity:0}}"
           ".ru{stroke-dasharray:100;animation:ru 7s ease-in-out infinite}@keyframes ru{0%{stroke-dashoffset:100}55%,80%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}")
    return o, css, ""

def escena_educosmos():
    """Los planetas recorren las órbitas medidas en la escena original, con su perspectiva."""
    P = MOV["orbitas"]; s = P["sol"]; atras = frente = css = ""
    for n, seg in (("saturn", 70), ("jupiter", 46), ("mars", 30), ("earth", 22), ("venus", 15), ("mercury", 10)):
        R, pts = P[n]["R"], P[n]["pts"]; cerca = [q[2] > 1 for q in pts]; N = len(pts); atraso = {"saturn": .02, "jupiter": .78, "mars": .52, "earth": .36, "venus": .02, "mercury": .8}[n] * seg
        css += f".{n}{{animation:{n} {seg}s linear -{atraso:.1f}s infinite}}@keyframes {n}{{" + "".join(f"{100*k/N:.4g}%{{transform:translate({x:g}px,{y:g}px) scale({z:g})}}" for k, (x, y, z) in enumerate(pts + pts[:1])) + "}"
        esc = max(q[2] for q in pts); im = imagen(f"astro-{n}", -R, -R, 2 * R, 2 * R)
        # El tamaño medido corresponde al punto donde se fotografió el planeta.
        im = f'<g transform="scale({1/P[n]["z"]:.3f})">{im}</g>'
        if n in ("venus", "mercury", "earth"):
            cambios = [k for k in range(N) if cerca[k] != cerca[k - 1]]
            for capa, ver in (("a", False), ("b", True)):
                css += f".{n}{capa}{{animation:{n}{capa} {seg}s step-end -{atraso:.1f}s infinite}}@keyframes {n}{capa}{{0%{{opacity:{int(cerca[0]==ver)}}}" + "".join(f"{100*k/N:.4g}%{{opacity:{int(cerca[k]==ver)}}}" for k in cambios) + "}"
                g = f'<g class="{n}{capa}"><g class="{n}">{im}</g></g>'
                if ver: frente += g
                else: atras += g
        else: frente = f'<g class="{n}">{im}</g>' + frente
    o = imagen("educosmos-1", 0, 0, 840, 410) + f'<circle cx="{s["x"]}" cy="{s["y"]}" r="96" fill="url(#cor)" class="cor"/>' + atras + imagen("astro-sol", s["x"] - s["R"], s["y"] - s["R"], 2 * s["R"], 2 * s["R"]) + frente
    css += ".cor{transform-box:fill-box;transform-origin:center;animation:cor 4s ease-in-out infinite}@keyframes cor{50%{transform:scale(1.25);opacity:.45}}"
    return o, css, '<radialGradient id="cor"><stop offset=".3" stop-color="#FFB02E" stop-opacity=".75"/><stop offset="1" stop-color="#FF7A00" stop-opacity="0"/></radialGradient>'

def escena_museo():
    """El carrusel de la página: cada sala entra con un acercamiento lento."""
    o = "".join(f'<g class="{f"f{k}" if k else ""}">{imagen(f"museo-{k+1}", 0, 0, 840, 410, """class="zo mv" """)}</g>' for k in range(3))
    o += f'<rect y="404" width="840" height="6" fill="{ACENTO}" class="av"/>'
    return o, etapas(3, 5, 1) + etapas(3, 5, 2) + ".zo{transform-origin:62% 45%;animation:zo 7.5s ease-in-out infinite alternate}@keyframes zo{to{transform:scale(1.09)}}.av{animation:av 5s linear infinite}@keyframes av{from{transform:scaleX(0)}}", ""

PROYECTOS = (
    ("folio", escena_folio, "FOLIO", "Librería digital con carrito, roles, dashboards, búsqueda inteligente y una vista 3D.", "JavaScript, Node.js, Express, PostgreSQL, Three.js, GSAP", "Ver demo"),
    ("geokipu", escena_geokipu, "GeoKipu", "Ubicación compartida con consentimiento para grupos de confianza, en web y móvil.", "React, Vite, Express, MongoDB, Expo / React Native", "Ver código"),
    ("educosmos", escena_educosmos, "EduCosmos 4", "Sistema Solar en 3D con perfiles, minijuegos, ranking y bitácora, alineado con el ODS 4.", "Java, JSP / Servlets, PostgreSQL, Three.js, Maven / Tomcat", "Ver código"),
    ("museo", escena_museo, "Museo Alberto Mena Caamaño", "Recorrido cultural con galería multimedia, evaluación interactiva y tema claro u oscuro.", "HTML, CSS, JavaScript, GSAP, AOS", "Ver demo"),
)

def proyectos():
    w, h, ih = 840, 760, 410
    for k, (n, escena, titulo, texto, tec, accion) in enumerate(PROYECTOS):
        o, css, defs = escena(); defs += f'<clipPath id="vista"><rect width="{w}" height="{ih}"/></clipPath>'
        tit, c = descifrar(titulo, 40, ih + 80, 43, TEXTO, 13, 1.5 + 2.6 * k, 1.3, ancla="i"); css += c
        ls, lt = parrafo(texto, 30, 760), parrafo(tec, 26, 500); assert len(ls) == 2 and len(lt) <= 2, (n, ls, lt)
        o = fondo(w, h) + f'<g clip-path="url(#vista)">{o}</g>' + tit + lineas(ls, 40, ih + 142, 30) + lineas(lt, 40, ih + 258, 26, SUAVE) + boton(accion, 800, ih + 246, 28)
        documento(f"{DIR}{n}.svg", w, h, titulo, o, css, radio=22, aire=6, defs=defs)

# ---------- Laboratorio ----------
def mini(n):
    """Cómo funciona cada práctica, en un dibujo de 150 × 110."""
    c = lambda x, y, r, k="", cl="", d=0: f'<circle cx="{x}" cy="{y}" r="{r}" {k}{f""" class="{cl}" style="animation-delay:{d}s" """ if cl else ""}/>'
    li, ac = f'fill="none" stroke="{TRAZO}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"', f'fill="{ACENTO}"'
    if n == "mfa":
        o = f'<rect x="14" y="12" width="122" height="62" rx="12" {li}/><path d="M34 74v18l20-18" {li}/>' + "".join(c(38 + k * 25, 43, 7, ac, "co", k * .35) for k in range(4))
        return o, ".co{opacity:.2;animation:co 3.2s infinite}@keyframes co{0%{opacity:.2}10%,75%{opacity:1}85%,100%{opacity:.2}}"
    if n == "pong":
        o = f'<rect x="8" y="8" width="134" height="94" rx="8" {li}/><path d="M75 16V96" {li} stroke-dasharray="6 9"/><rect x="18" y="30" width="7" height="30" rx="3" {ac} class="pi"/><rect x="125" y="44" width="7" height="30" rx="3" {ac} class="pd"/>' + c(0, 0, 6, f'fill="{TEXTO}"', "bo")
        return o, ".bo{animation:bo 3s linear infinite}@keyframes bo{0%,100%{transform:translate(32px,46px)}25%{transform:translate(76px,90px)}50%{transform:translate(118px,58px)}75%{transform:translate(72px,18px)}}.pi{animation:pi 3s ease-in-out infinite}@keyframes pi{50%{transform:translateY(24px)}}.pd{animation:pd 3s ease-in-out infinite}@keyframes pd{50%{transform:translateY(-6px)}}"
    if n == "master-worker":
        ls = [f"M75 30V52H{x}V78" for x in (24, 75, 126)]; g, css = pistas(ls, 2.6, 3)
        return g + f'<rect x="55" y="8" width="40" height="24" rx="6" {ac}/>' + "".join(f'<rect x="{x-17}" y="78" width="34" height="22" rx="6" {li} class="wk" style="animation-delay:{k*.5}s"/>' for k, x in enumerate((24, 75, 126))), css + ".wk{animation:wk 2.6s infinite}@keyframes wk{60%{stroke-opacity:.3}}"
    if n == "grpc":
        g, css = pistas(["M44 40H106", "M106 70H44"], 2, 3)
        return g + f'<rect x="8" y="24" width="36" height="62" rx="8" {li}/><rect x="106" y="24" width="36" height="62" rx="8" {li}/>' + c(26, 55, 6, ac, "co") + c(124, 55, 6, ac, "co", 1), css + ".co{animation:co 2s infinite}@keyframes co{50%{opacity:.2}}"
    if n == "perceptron":
        o = f'<path d="M14 8V100H140" {li}/>' + "".join(c(x, y, 5.5, ac) for x, y in ((34, 28), (52, 44), (30, 56), (62, 22))) + "".join(c(x, y, 5.5, f'fill="{TRAZO}"') for x, y in ((92, 80), (116, 62), (104, 48), (126, 84)))
        return o + f'<path d="M75 4V100" stroke="{TEXTO}" stroke-width="3.5" stroke-linecap="round" class="re"/>', ".re{transform-origin:75px 52px;transform:rotate(38deg);animation:re 5s ease-in-out infinite}@keyframes re{0%{transform:rotate(-50deg)}30%{transform:rotate(12deg)}50%{transform:rotate(56deg)}65%,100%{transform:rotate(38deg)}}"
    ls = [f"M22 {a}L75 {b}" for a in (30, 80) for b in (30, 80)] + [f"M75 {a}L128 55" for a in (30, 80)]; g, css = pistas(ls, 2.4, 2.5)
    return g + "".join(c(x, y, 10, f'fill="{PANEL}" stroke="{TRAZO}" stroke-width="3"') for x, y in ((22, 30), (22, 80), (75, 30), (75, 80))) + c(128, 55, 11, ac, "co"), css + ".co{animation:co 2.4s infinite}@keyframes co{50%{opacity:.35}}"

LAB = (
    ("mfa", "MFA con Telegram", "Acceso en dos pasos con códigos de un solo uso.", "Pyro4 y SQLite"),
    ("pong", "Pong Neon", "Juego en tiempo real entre dos computadoras.", "Pygame y UDP"),
    ("master-worker", "Master–Worker", "Reparto de tareas con detección de fallos.", "TCP / UDP e hilos"),
    ("grpc", "Pagos con gRPC", "Microservicio que valida pagos y detecta fraude.", "gRPC y Python"),
    ("perceptron", "Perceptrón", "Separa puntos en dos clases, paso a paso.", "Python y Jupyter"),
    ("xor", "Red neuronal XOR", "Red multicapa 2–2–1 con backpropagation.", "Python y Jupyter"),
)

def laboratorio():
    for n, titulo, texto, tec in LAB:
        assert ancho(texto, 26) < 600, (n, ancho(texto, 26)); d, css = mini(n)
        o = fondo(840, 180) + f'<rect width="184" height="180" fill="{FONDO}"/><g transform="translate(17 35)">{d}</g>' + T(titulo, 212, 60, 32, TEXTO, "t") + T(texto, 212, 104, 26) + T(tec, 212, 146, 25, SUAVE)
        documento(f"{DIR}lab-{n}.svg", 840, 180, titulo, o, css, radio=22, aire=6)

# ---------- Tecnologías ----------
STACK = (
    ("Frontend", (("html5", "HTML"), ("css3", "CSS"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), ("react", "React"), ("vite", "Vite"), ("threedotjs", "Three.js"))),
    ("Backend", (("openjdk", "Java"), ("python", "Python"), ("nodedotjs", "Node.js"), ("express", "Express"), ("flask", "Flask"), ("spring", "Spring"), ("postman", "Postman"))),
    ("Datos, IA y nube", (("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("mongodb", "MongoDB"), ("supabase", "Supabase"), ("scikitlearn", "scikit-learn"), ("docker", "Docker"), ("amazonaws", "AWS"))),
    ("Herramientas", (("git", "Git"), ("github", "GitHub"), ("figma", "Figma"), ("linux", "Linux"), ("powershell", "PowerShell"), ("visualstudiocode", "VS Code"), ("visualstudio", "Visual Studio"))))

def stack(movil):
    """Un pulso baja por cada columna y enciende las tecnologías a su paso."""
    w, h, cols = (600, 1010, 2) if movil else (1200, 510, 4)
    mx = 40 if movil else 56; paso = (w - 2 * mx + 24) / cols; o = fondo(w, h); caminos = []
    for k, (cat, tec) in enumerate(STACK):
        x, y = mx + (k % cols) * paso, 74 + (k // cols) * 480
        o += T(cat, x, y, 25, TEXTO, "t")
        for i, (ic, n) in enumerate(tec): o += f'<g class="te" style="animation-delay:{k*.45+i*.28-9:.2f}s">{icono(ic, x, y + 34 + i * 52, 28, "currentColor")}{T(n, x + 44, y + 57 + i * 52, 26, "currentColor")}</g>'
    documento(f"{DIR}stack{'-movil' if movil else ''}.svg", w, h, "Tecnologías por categoría", o, f".te{{color:{SUAVE};animation:te 5.4s infinite}}@keyframes te{{0%,16%,100%{{color:{SUAVE}}}5%{{color:{ACENTO}}}}}")

# ---------- Experiencia y cierre ----------
def waffle(x, y, l):
    """Waffle a línea que se dibuja solo, con la miel cayendo."""
    q = l / 4; r = "".join(f"M{q*k:g} 0V{l}M0 {q*k:g}H{l}" for k in (1, 2, 3))
    miel = f"M{-q*.1:g} {q*.9:g}Q{l*.25:g} {-q*.5:g} {l*.52:g} {q*.5:g}T{l+q*.1:g} {q*.8:g}V{q*1.7:g}Q{l*.93:g} {q*2.5:g} {l*.86:g} {q*1.6:g}T{l*.68:g} {q*2.2:g}V{q*2.9:g}Q{l*.61:g} {q*3.6:g} {l*.54:g} {q*2.8:g}T{l*.36:g} {q*1.8:g}Q{l*.27:g} {q*1.2:g} {l*.2:g} {q*2:g}T{-q*.1:g} {q*1.8:g}Z"
    return (f'<g transform="translate({x} {y})"><rect width="{l}" height="{l}" rx="{q*.7:g}" fill="none" stroke="{TRAZO}" stroke-width="4" pathLength="1" class="wa"/><path d="{r}" stroke="{TRAZO}" stroke-width="4" pathLength="1" class="wa"/><path d="{miel}" fill="{ACENTO}" class="mi"/></g>',
            ".wa{stroke-dasharray:1;animation:wa 8s ease-in-out -1.6s infinite}@keyframes wa{0%{stroke-dashoffset:1}25%,92%{stroke-dashoffset:0}100%{stroke-dashoffset:-1}}.mi{transform-origin:0 0;animation:mi 8s ease-in-out -1.6s infinite}@keyframes mi{0%,24%{transform:scaleY(0);opacity:0}30%{opacity:1}48%,90%{transform:none;opacity:1}98%,100%{transform:none;opacity:0}}")

def waffles(movil):
    w, h = (600, 440) if movil else (1200, 220)
    if movil:
        d, css = waffle(235, 44, 130)
        o = d + T("Sweet and Waffles", 300, 244, 44, TEXTO, "t", "m") + T("Marketing y publicidad de la pastelería", 300, 298, 28, SUAVE, "p", "m") + boton("Ver Instagram", 300 + (ancho("Ver Instagram", 27, "q") + 45.9) / 2, 342, 27)
    else:
        d, css = waffle(60, 48, 124)
        o = d + T("Sweet and Waffles", 236, 106, 46, TEXTO, "t") + T("Marketing y publicidad de la pastelería", 236, 154, 27, SUAVE) + boton("Ver Instagram", 1152, 84, 25)
    documento(f"{DIR}waffles{'-movil' if movil else ''}.svg", w, h, "Sweet and Waffles", fondo(w, h) + o, css)

def cierre(movil):
    """Las tres frases se encienden por turnos sobre el mismo circuito de la portada."""
    frases = ("Código limpio.", "Diseño intencional.", "Mejora continua."); w, h = (600, 360) if movil else (1200, 260); cx = w / 2
    o = fondo(w, h, FONDO) + f'<rect width="{w}" height="{h}" fill="url(#luz)"/>'
    ys = (24, 48, h - 48, h - 24); lado = lambda y, s: f"M{cx} {y}H{cx+s*(cx-(150 if y in (24, h-24) else 90)):g}L{cx+s*(cx-(150 if y in (24, h-24) else 90)+(24 if y < h/2 else 24)):g} {y+(24 if y < h/2 else -24)}H{cx+s*(cx+6):g}"
    c, css = pistas([lado(y, s) for y in ys for s in (-1, 1)], 5); o += c
    if movil: o += "".join(f'<g class="fr" style="animation-delay:{k*2-6}s">{T(s, 300, 122 + k * 70, 42, "currentColor", "t", "m")}</g>' for k, s in enumerate(frases))
    else:
        x = 600 - ancho(" ".join(frases), 34, "t") / 2
        for k, s in enumerate(frases): o += f'<g class="fr" style="animation-delay:{k*2-6}s">{T(s, x, 142, 34, "currentColor", "t")}</g>'; x += ancho(s + " ", 34, "t")
    css += f".fr{{color:{TEXTO};animation:fr 6s infinite}}@keyframes fr{{0%,36%,100%{{color:{TEXTO}}}10%,26%{{color:{ACENTO}}}}}"
    documento(f"{DIR}cierre{'-movil' if movil else ''}.svg", w, h, " ".join(frases), o, css, defs=CIELO(".5", ".6"))

if __name__ == "__main__":
    botones(); proyectos(); laboratorio()
    for m in (False, True): portada(m); titulos(m); vigia(m); stack(m); waffles(m); cierre(m)
