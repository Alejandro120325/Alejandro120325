"""Genera las piezas del README v2 en assets/perfil/.

    pip install fonttools
    python scripts/perfil.py

Las ilustraciones de los proyectos son las originales de arte_perfil.py.
"""
import random
import arte_perfil as arte
from sistema import *

DIR = "assets/perfil/"

# ---------- Banner ----------
def banner(movil):
    w, h = (600, 850) if movil else (1200, 560)
    cx = w / 2; r = random.Random(4)
    arte.VERDE, arte.CIAN, arte.ORO = NIEVE, ORO, AMBAR
    por = lambda k0: (lambda k: f'class="lt" style="animation-delay:{(k + k0) * .14:.2f}s"')
    if movil:
        t = T("Alejandro", cx, 128, 104, NIEVE, 800, "m", por_letra=por(0)) + T("Ojeda", cx, 230, 104, NIEVE, 800, "m", por_letra=por(9))
        t += T("Estudiante de Ingeniería en", cx, 304, 33, AMBAR, 500, "m") + T("Ciencias de la Computación", cx, 346, 33, AMBAR, 500, "m") + T("Quito, Ecuador", cx, 396, 28, SUAVE, 500, "m")
        vx, vy, vw, vh, z, alto = 40, 436, 520, 226, 25, 36
        piezas = arte.rack(70, 814, 130, 4, 2) + arte.base_datos(465, 800, 65, 4)
        pistas = [f"M200 {y}H400" for y in (728, 756, 784)] + ["M135 706V662", "M465 700V662"]
    else:
        t = T("Alejandro Ojeda", cx, 156, 124, NIEVE, 800, "m", por_letra=por(0))
        t += T("Estudiante de Ingeniería en Ciencias de la Computación", cx, 216, 34, AMBAR, 500, "m") + T("Quito, Ecuador", cx, 262, 27, SUAVE, 500, "m")
        vx, vy, vw, vh, z, alto = 370, 304, 460, 212, 22, 33
        piezas = arte.rack(64, 516, 132, 7, 2) + arte.base_datos(1070, 502, 66, 7)
        pistas = []
        for a, b in ((342, 372), (388, 398), (436, 424), (480, 450)):
            pistas += [f"M196 {a}H252L{252+abs(a-b)} {b}H370", f"M830 {b}H{948-abs(a-b)}L948 {a}H1004"]
    lineas = ["productos full-stack", "detección de phishing", "mundos 3D para aprender", "sistemas distribuidos"]
    v = (f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="14" fill="{TINTA}" stroke="{ORO}" stroke-opacity=".7" stroke-width="2"/>'
         + T("> alejandro construye", cx, vy + 14 + alto, z, AMBAR, "mono", "m"))
    css, t0 = "", 6
    for k, s in enumerate(lineas):
        y, an = vy + 22 + alto * (k + 2), ancho(s, z, "mono")
        a, b = t0 + k * 9, t0 + k * 9 + 7
        css += f"@keyframes k{k}{{0%,{a}%{{transform:scaleX(0)}}{b}%,97%{{transform:none}}97.1%,100%{{transform:scaleX(0)}}}}.k{k}{{transform-box:fill-box;transform-origin:left;animation:k{k} 18s steps({len(s)}) infinite}}"
        v += f'<clipPath id="k{k}"><rect x="{cx-an/2:.1f}" y="{y-z}" width="{an+1:.1f}" height="{z*1.5}" class="k{k}"/></clipPath><g clip-path="url(#k{k})">{T(s, cx, y, z, NIEVE, "mono", "m")}</g>'
    red = "".join(f'<path d="{d}" stroke="{LINEA}" stroke-width="3"/>' for d in pistas)
    red += "".join(f'<path d="{d}" pathLength="100" stroke="{(AMBAR, NIEVE)[(k//2)%2]}" stroke-width="3.5" class="dato" style="animation-delay:-{(k//2)*.8:.1f}s"/>' for k, d in enumerate(pistas))
    est = "".join(f'<circle cx="{r.random()*w:.0f}" cy="{r.random()*h*.5:.0f}" r="{r.choice((.9, 1.3, 1.7))}" fill="{NIEVE}" class="es" style="animation-delay:-{r.random()*6:.1f}s"/>' for _ in range(24 if movil else 40))
    css += (".es{animation:es 6s ease-in-out infinite}@keyframes es{50%{opacity:.15}}"
            f".lt{{animation:lt 9s ease-in-out infinite}}@keyframes lt{{0%,16%,100%{{fill:{NIEVE}}}7%{{fill:{AMBAR}}}}}"
            ".dato{stroke-dasharray:14 86;stroke-linecap:round;animation:dato 3.2s linear infinite}@keyframes dato{from{stroke-dashoffset:114}to{stroke-dashoffset:14}}"
            ".led{animation:led 2s steps(2,jump-none) infinite}@keyframes led{to{opacity:.25}}")
    fondo = f'<linearGradient id="fondo" x2="0" y2="1"><stop stop-color="{NOCHE}"/><stop offset="1" stop-color="{PANEL}"/></linearGradient>'
    documento(f"{DIR}banner{'-movil' if movil else ''}.svg", w, h, "Alejandro Ojeda, estudiante de Ingeniería en Ciencias de la Computación. Quito, Ecuador",
              f'<rect width="{w}" height="{h}" fill="url(#fondo)"/>{est}<g fill="none" stroke-linejoin="round">{red}</g>{piezas}{v}{t}', css, fondo, quieto=".dato{opacity:0}")

# ---------- Botones de contacto ----------
def botones():
    for n, s, i in (("linkedin", "LinkedIn", "linkedin"), ("correo", "Correo", "gmail"), ("instagram", "Instagram", "instagram"), ("github", "GitHub", "github")):
        an = ancho(s, 30, 800); x = (320 - an - 46) / 2
        documento(f"{DIR}boton-{n}.svg", 320, 88, s, f'<rect width="320" height="88" fill="{NOCHE}"/>' + icono(i, x, 28, 32, AMBAR) + T(s, x + 46, 55, 30, NIEVE, 800), radio=16, aire=0)

# ---------- Logro ----------
def logro(movil):
    w, h = (600, 480) if movil else (1200, 420)
    cx, D = w / 2, 12
    c = T("Top 2 del Reto 1", cx, 104 if movil else 124, 66 if movil else 100, AMBAR, 800, "m", 'class="oro"')
    if movil: c += T("Hackatón Código Confianza 2026", cx, 160, 32, NIEVE, 500, "m") + T("IESS, Quito", cx, 200, 27, SUAVE, 500, "m")
    else: c += T("Hackatón Código Confianza 2026 del IESS", cx, 184, 36, NIEVE, 500, "m")
    oy, dx, r = (310, 50, 17) if movil else (282, 66, 19)
    for i in range(11):
        cl = "dos" if i in (4, 6) else "seis" if i in (1, 3, 7, 9) else "once"
        x = cx + (i - 5) * dx
        c += f'<g class="{cl}"><path d="M{x-r} {oy+46}V{oy-6}A{r} {r} 0 0 1 {x+r} {oy-6}V{oy+46}Z" fill="{AMBAR}"/><path d="M{x} {oy-26}V{oy+46}M{x-r} {oy+10}H{x+r}" stroke="{NOCHE}" stroke-width="3"/></g>'
    for k, s in enumerate(("Compitieron 11 equipos", "Seis llegaron a la final", "LOS-J quedó entre los dos del Reto 1")):
        c += T(s, cx, oy + 108, 29, NIEVE, 500, "m", f'class="e{k}"')
    css = (f".once{{opacity:.14;animation:once {D}s infinite}}@keyframes once{{0%,24%,100%{{opacity:1}}30%,96%{{opacity:.14}}}}"
           f".seis{{opacity:.32;animation:seis {D}s infinite}}@keyframes seis{{0%,54%,100%{{opacity:1}}60%,96%{{opacity:.32}}}}"
           f".e0,.e1{{opacity:0}}.e0{{animation:e0 {D}s infinite}}.e1{{animation:e1 {D}s infinite}}.e2{{animation:e2 {D}s infinite}}"
           "@keyframes e0{0%,24%,100%{opacity:1}27%,97%{opacity:0}}@keyframes e1{0%,28%{opacity:0}31%,54%{opacity:1}57%,100%{opacity:0}}@keyframes e2{0%,58%{opacity:0}61%,95%{opacity:1}97%,100%{opacity:0}}"
           ".oro{animation:oro 5s ease-in-out infinite}@keyframes oro{50%{fill:#FFE7A8}}")
    documento(f"{DIR}logro{'-movil' if movil else ''}.svg", w, h, "Top 2 del Reto 1 en la Hackatón Código Confianza 2026 del IESS",
              f'<rect width="{w}" height="{h}" fill="url(#f)"/>{c}', css, f'<radialGradient id="f" cy=".35" r=".8"><stop stop-color="{PANEL}"/><stop offset="1" stop-color="{NOCHE}"/></radialGradient>')

# ---------- Tarjetas ----------
def fila(palabras, cx, y, z, color, hueco):
    x = cx - (sum(ancho(p, z) for p in palabras) + hueco * (len(palabras) - 1)) / 2; o = ""
    for k, p in enumerate(palabras):
        o += T(p, x, y, z, color)
        x += ancho(p, z) + hueco
        if k < len(palabras) - 1: o += f'<path d="M{x-hueco/2:.1f} {y-z*.72:.1f}v{z*.84:.1f}" stroke="{ORO}" stroke-opacity=".45" stroke-width="2"/>'
    return o

def tarjeta(nombre, w, titulo, texto, tec, accion, pieza=None, lineas=2, z=(44, 30, 26), margen=40):
    """Ilustración, título, descripción, tecnologías y acción, siempre en las mismas posiciones."""
    cx, y, css, defs, c = w / 2, 0, "", "", f'<rect width="{w}" height="4000" fill="{NOCHE}"/>'
    if pieza:
        pw, ph, cuerpo, css, defs = pieza
        y = round(w * ph / pw)
        c += f'<svg width="{w}" height="{y}" viewBox="0 0 {pw} {ph}">{cuerpo}</svg><path d="M0 {y}H{w}" stroke="{ORO}" stroke-opacity=".32" stroke-width="2"/>'
    y += z[0] + 28
    c += T(titulo, cx, y, z[0], NIEVE, 800, "m")
    ls = parrafo(texto, z[1], w - 2 * margen)
    assert len(ls) <= lineas, (nombre, ls)
    y += z[1] * 1.6 + (lineas - len(ls)) * z[1] * .68
    for k, l in enumerate(ls): c += T(l, cx, y + k * z[1] * 1.36, z[1], SUAVE, 500, "m")
    y += (len(ls) - 1) * z[1] * 1.36 + (lineas - len(ls)) * z[1] * .68
    if tec:
        filas = tec if isinstance(tec[0], (list, tuple)) else [tec]
        for f in filas:
            y += z[2] * 1.9
            assert sum(ancho(p, z[2]) for p in f) + 30 * (len(f) - 1) <= w - 40, (nombre, f)
            c += fila(f, cx, y, z[2], AMBAR, 30)
    if accion:
        y += z[2] * 1.5; an = ancho(accion, z[2], 800) + 56; al = z[2] * 1.9
        c += f'<rect x="{cx-an/2:.1f}" y="{y:.1f}" width="{an:.1f}" height="{al:.1f}" rx="{al/2:.1f}" fill="{ORO}"/>' + T(accion, cx, y + al * .67, z[2], NOCHE, 800, "m")
        y += al
    h = round(y + 32)
    documento(f"{DIR}{nombre}.svg", w, h, titulo, c, css, defs, quieto=".esc{opacity:0}", aire=6 if w == 840 else 4)
    return h

def tarjetas():
    d = "Revisa correos sospechosos y explica por qué podrían ser phishing, sin que los datos salgan del equipo."
    tarjeta("vigia", 1200, "Vigía IESS", d, ["Python", "Flask", "scikit-learn", "ONNX Runtime", "JavaScript", "GitHub Actions"], "Ver código", ilustracion(arte.vigia, False)["vigia.svg"], z=(54, 32, 28), margen=150)
    tarjeta("vigia-movil", 600, "Vigía IESS", d, [["Python", "Flask", "scikit-learn"], ["ONNX Runtime", "JavaScript"], ["GitHub Actions"]], "Ver código", ilustracion(arte.vigia, True)["vigia-movil.svg"], 4, z=(48, 29, 26), margen=36)
    alturas = set()
    for fn, titulo, texto, tec, accion in (
        ("folio", "FOLIO", "Librería digital con carrito, roles, dashboards, búsqueda inteligente y una vista 3D.", [["JavaScript", "Node.js", "Express"], ["PostgreSQL", "Three.js", "GSAP"]], "Ver demo"),
        ("museo", "Museo Alberto Mena Caamaño", "Recorrido cultural con galería multimedia, evaluación interactiva y tema claro u oscuro.", [["HTML", "CSS", "JavaScript"], ["GSAP", "AOS"]], "Ver demo"),
        ("geokipu", "GeoKipu", "Ubicación compartida con consentimiento para grupos de confianza, en web y móvil.", [["React", "Vite", "Express"], ["MongoDB", "Expo / React Native"]], "Ver código"),
        ("educosmos", "EduCosmos 4", "Sistema Solar en 3D con perfiles, minijuegos, ranking y bitácora, alineado con el ODS 4.", [["Java", "JSP / Servlets", "PostgreSQL"], ["Three.js", "Maven / Tomcat"]], "Ver código")):
        alturas.add(tarjeta(fn, 840, titulo, texto, tec, accion, ilustracion(getattr(arte, fn))[f"{fn}-movil.svg"], 2, (50, 34, 31)))
    for n, titulo, texto, tec in (
        ("lab-mfa", "MFA con Telegram", "Inicio de sesión en dos pasos con códigos de un solo uso y contraseñas PBKDF2.", ["Pyro4", "SQLite"]),
        ("lab-pong", "Pong Neon", "Juego multijugador en tiempo real entre dos computadoras.", ["Pygame", "UDP"]),
        ("lab-master-worker", "Master–Worker", "Reparto de tareas entre equipos, con heartbeats y detección de fallos.", ["TCP / UDP", "Hilos"]),
        ("lab-grpc", "Pagos con gRPC", "Microservicio que valida pagos y detecta fraude en comercio electrónico.", ["gRPC", "Python"]),
        ("lab-perceptron", "Perceptrón", "Clasificación de puntos en dos clases, implementada paso a paso.", ["Python", "Jupyter"]),
        ("lab-xor", "Red neuronal XOR", "Red multicapa 2–2–1 entrenada con backpropagation.", ["Python", "Jupyter"])):
        alturas.add(-tarjeta(n, 840, titulo, texto, tec, None, z=(46, 34, 31)))
    assert len(alturas) == 2, alturas
    wf = ilustracion(arte.waffles)
    for m, w in (("", 1200), ("-movil", 600)):
        tarjeta("waffles" + m, w, "Sweet and Waffles", "Marketing y publicidad", None, "Ver Instagram", wf[f"waffles{m}.svg"], 1, z=(50, 32, 28) if w == 1200 else (44, 30, 26))

# ---------- Stack ----------
STACK = (
    ("Frontend", (("html5", "HTML"), ("css3", "CSS"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), ("react", "React"), ("vite", "Vite"), ("threedotjs", "Three.js"))),
    ("Backend", (("openjdk", "Java"), ("python", "Python"), ("nodedotjs", "Node.js"), ("express", "Express"), ("flask", "Flask"), ("spring", "Spring"), ("postman", "Postman"))),
    ("Datos, IA y nube", (("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("mongodb", "MongoDB"), ("supabase", "Supabase"), ("scikitlearn", "scikit-learn"), ("docker", "Docker"), ("amazonaws", "AWS"))),
    ("Herramientas", (("git", "Git"), ("github", "GitHub"), ("figma", "Figma"), ("linux", "Linux"), ("powershell", "PowerShell"), ("visualstudiocode", "VS Code"), ("visualstudio", "Visual Studio"))))

def stack(movil):
    bw, bh = 600, 330
    w, h = (bw, bh * 4) if movil else (bw * 2, bh * 2)
    c = f'<rect width="{w}" height="{h}" fill="{NOCHE}"/>'
    for k, (cat, tec) in enumerate(STACK):
        x0, y0 = (0, k * bh) if movil else ((k % 2) * bw, (k // 2) * bh)
        c += T(cat, x0 + bw / 2, y0 + 58, 32, AMBAR, 800, "m")
        for i, (ic, n) in enumerate(tec):
            fila_, col, tot = (0, i, 4) if i < 4 else (1, i - 4, 3)
            x, y = x0 + bw / 2 + (col - (tot - 1) / 2) * 136, y0 + 92 + fila_ * 112
            c += icono(ic, x - 24, y, 48) + T(n, x, y + 80, 21, SUAVE, 500, "m")
    ln = "".join(f"M40 {bh*k}H560" for k in (1, 2, 3)) if movil else f"M{bw} 40V{bh-24}M{bw} {bh+24}V{h-40}M40 {bh}H{bw-24}M{bw+24} {bh}H{w-40}"
    c += f'<path d="{ln}" stroke="{ORO}" stroke-opacity=".32" stroke-width="2"/>'
    documento(f"{DIR}stack{'-movil' if movil else ''}.svg", w, h, "Stack tecnológico por categorías", c)

# ---------- Especialidades ----------
def especialidades(movil):
    bw, bh = 600, 200
    w, h = (bw, bh * 4) if movil else (bw * 2, bh * 2)
    c = f'<rect width="{w}" height="{h}" fill="{NOCHE}"/>'
    for k, (a, b) in enumerate((("Desarrollo full-stack", "APIs, bases de datos e interfaces responsivas"), ("Ciberseguridad", "Phishing explicable y cultura digital"),
                                ("Inteligencia artificial", "Del perceptrón a las redes multicapa"), ("Sistemas distribuidos", "gRPC, Pyro4 y sockets multihilo"))):
        x, y = (300, k * bh) if movil else ((k % 2) * bw + 300, (k // 2) * bh)
        c += T(a, x, y + 96, 38, AMBAR, 800, "m") + T(b, x, y + 142, 25, NIEVE, 500, "m")
    ln = "".join(f"M40 {bh*k}H560" for k in (1, 2, 3)) if movil else f"M{bw} 40V{bh-24}M{bw} {bh+24}V{h-40}M40 {bh}H{bw-24}M{bw+24} {bh}H{w-40}"
    c += f'<path d="{ln}" stroke="{ORO}" stroke-opacity=".32" stroke-width="2"/>'
    documento(f"{DIR}especialidades{'-movil' if movil else ''}.svg", w, h, "Especialidades: desarrollo full-stack, ciberseguridad, inteligencia artificial y sistemas distribuidos", c)

# ---------- Cierre ----------
def cierre(movil):
    w, h = (600, 560) if movil else (1200, 460)
    cx, s = w / 2, h - 110
    def par(p): return " ".join(f"{'L' if i else 'M'}{cx-a:.0f} {b}" for i, (a, b) in enumerate(reversed(p))) + " " + " ".join(f"L{cx+a:.0f} {b}" for a, b in p)
    cima = s - 150
    monte = par([(30, cima), (62, cima + 34), (110, cima + 78), (190, s - 28), (300, s + 20), (430, s + 70)]) + "Z"
    nieve = f"M{cx-30} {cima}H{cx+30}L{cx+62} {cima+34}L{cx+84} {cima+55}L{cx+52} {cima+46}L{cx+30} {cima+72}L{cx} {cima+50}L{cx-30} {cima+72}L{cx-52} {cima+46}L{cx-84} {cima+55}L{cx-62} {cima+34}Z"
    lomas = "".join(f'<path d="{par([(0, s + a), (90, s + a + 10), (180, s + a - 12), (330, s + a + 14), (450, s + a - 6), (w, s + a + 8)])} L{w+60} {h}L-60 {h}Z" fill="{col}"/>' for a, col in ((14, "#121A3A"), (48, "#0D1430"), (80, NOCHE)))
    if movil: t = "".join(T(x, cx, 78 + k * 54, 46, NIEVE, 800, "m") for k, x in enumerate(("Código limpio.", "Diseño intencional.", "Mejora continua.")))
    else: t = T("Código limpio. Diseño intencional. Mejora continua.", cx, 92, 42, NIEVE, 800, "m")
    sol = f'<g class="sol"><circle cx="{cx}" cy="{cima+8}" r="190" fill="url(#h)"/><circle cx="{cx}" cy="{cima+8}" r="62" fill="{AMBAR}"/></g>'
    css = ".sol{animation:sol 12s ease-in-out infinite}@keyframes sol{0%,25%,100%{transform:none}60%,65%{transform:translateY(80px)}}"
    documento(f"{DIR}cierre{'-movil' if movil else ''}.svg", w, h, "Código limpio. Diseño intencional. Mejora continua.",
              f'<rect width="{w}" height="{h}" fill="url(#c)"/>{sol}<path d="{monte}" fill="#1B2650"/><path d="{nieve}" fill="{NIEVE}"/>{lomas}{t}', css,
              f'<linearGradient id="c" x2="0" y2="1"><stop stop-color="{NOCHE}"/><stop offset=".6" stop-color="#1A2450"/><stop offset=".8" stop-color="#5A4B45"/></linearGradient>'
              f'<radialGradient id="h"><stop stop-color="{AMBAR}" stop-opacity=".55"/><stop offset="1" stop-color="{AMBAR}" stop-opacity="0"/></radialGradient>')

if __name__ == "__main__":
    tarjetas()
    for m in (False, True):
        banner(m); logro(m); especialidades(m); stack(m); cierre(m)
    botones()
