import tkinter as tk
import random
import math

# ── CONFIGURACIÓN ──────────────────────────────────────────────────────
ANCHO       = 600
ALTO        = 450
PASOS       = 120      # más pasos para alcanzar la plataforma
POBLACION   = 30
GRAVEDAD    = 0.04     # gravedad suave
EMPUJE      = 0.3      # empuje balanceado
VEL_MAX     = 3.0

# Posición inicial y plataforma
INICIO_X    = 100
INICIO_Y    = 80
PLAT_X      = 400      # más cerca del inicio
PLAT_Y      = 340
PLAT_W      = 80       # plataforma más ancha = más fácil de acertar

# Terreno (puntos del suelo)
TERRENO = [
    (0,   390), (80,  390), (120, 365), (160, 380),
    (200, 390), (240, 370), (300, 390), (350, 355),
    (380, 340), (430, 340), (470, 340), (510, 365),
    (550, 380), (600, 390)
]

# Colores
BG        = "#0a0a1a"
C_TERRENO = "#1a3a2a"
C_PLAT    = "#00ff88"
C_NAVE    = "#00cfff"
C_MEJOR   = "#00ff88"
C_POP     = "#ffffff"
C_TRAIL   = "#1a4a6a"
C_HUD     = "#00cfff"
C_CRASH   = "#ff4444"
C_ESTRELLAS = "#ffffff"

# ── ESTRELLAS DE FONDO ─────────────────────────────────────────────────
estrellas = [(random.randint(0, ANCHO), random.randint(0, ALTO - 80),
              random.uniform(0.5, 2.5)) for _ in range(120)]

# ── FÍSICA ─────────────────────────────────────────────────────────────
def simular(genes):
    """
    Simula la trayectoria de una nave dado un cromosoma de genes.
    Cada gen es (angulo, empuje_bool).
    Retorna lista de posiciones y estado final.
    """
    x, y   = float(INICIO_X), float(INICIO_Y)
    vx, vy = 0.0, 0.0
    trayectoria = [(x, y)]
    choco = False

    for (angulo, thrust) in genes:
        # Gravedad
        vy += GRAVEDAD

        # Empuje
        if thrust:
            vx += math.cos(angulo) * EMPUJE
            vy += math.sin(angulo) * EMPUJE

        # Limitar velocidad
        speed = math.hypot(vx, vy)
        if speed > VEL_MAX:
            vx = vx / speed * VEL_MAX
            vy = vy / speed * VEL_MAX

        x += vx
        y += vy

        # Límites laterales
        x = max(5.0, min(float(ANCHO - 5), x))

        # Colisión con terreno
        suelo_y = altura_terreno(x)
        if y >= suelo_y:
            y = suelo_y
            choco = True
            trayectoria.append((x, y))
            break

        # Salió por arriba
        if y < 0:
            y = 0.0

        trayectoria.append((x, y))

    return trayectoria, x, y, vx, vy, choco

def altura_terreno(x):
    """Interpolación lineal del terreno en posición x."""
    for i in range(len(TERRENO) - 1):
        x1, y1 = TERRENO[i]
        x2, y2 = TERRENO[i + 1]
        if x1 <= x <= x2:
            t = (x - x1) / (x2 - x1)
            return y1 + t * (y2 - y1)
    return ALTO

# ── ALGORITMO GENÉTICO ─────────────────────────────────────────────────
def crear_individuo():
    genes = []
    for _ in range(PASOS):
        angulo = random.uniform(-math.pi, math.pi)
        thrust = random.random() < 0.5
        genes.append((angulo, thrust))
    return genes

def fitness(ind):
    tray, fx, fy, vx, vy, choco = simular(ind)

    dist_x = abs(fx - PLAT_X)
    dist_y = abs(fy - PLAT_Y)
    dist   = math.hypot(dist_x, dist_y)
    vel    = math.hypot(vx, vy)

    en_plataforma = (PLAT_X - PLAT_W <= fx <= PLAT_X + PLAT_W
                     and abs(fy - PLAT_Y) < 15)

    # Guiar por distancia principalmente
    score = 2000.0 - dist * 3.0

    # Penalizar velocidad solo cuando ya esta cerca
    if dist < 150:
        score -= vel * 15.0

    if en_plataforma:
        score += 800
        if vel < 2.0:
            score += 400

    return score

def seleccionar(pob):
    return max(random.sample(pob, 5), key=fitness)

def cruzar(p1, p2):
    punto = random.randint(1, PASOS - 2)
    return p1[:punto] + p2[punto:]

def mutar(ind):
    nuevo = []
    for gen in ind:
        if random.random() < 0.15:
            nuevo.append((random.uniform(-math.pi, math.pi),
                          random.random() < 0.5))
        else:
            nuevo.append(gen)
    return nuevo

def evolucionar_poblacion(pob):
    # Élite: conservar el mejor
    elite = max(pob, key=fitness)
    nueva = [elite]
    while len(nueva) < POBLACION:
        p1   = seleccionar(pob)
        p2   = seleccionar(pob)
        hijo = mutar(cruzar(p1, p2))
        nueva.append(hijo)
    return nueva

# ── DIBUJO ─────────────────────────────────────────────────────────────
def dibujar_nave(canvas, x, y, angulo=0, color=C_NAVE, size=10):
    """Dibuja una nave alienígena con forma de platillo."""
    # Cuerpo ovalado
    canvas.create_oval(x - size, y - size//2,
                       x + size, y + size//2,
                       fill=color, outline="", tags="sim")
    # Cúpula
    canvas.create_oval(x - size//2, y - size,
                       x + size//2, y,
                       fill=color, outline="", tags="sim")
    # Luz inferior
    canvas.create_oval(x - 3, y + size//2 - 2,
                       x + 3, y + size//2 + 2,
                       fill="white", outline="", tags="sim")

def dibujar_terreno(canvas):
    puntos = []
    for (x, y) in TERRENO:
        puntos += [x, y]
    puntos += [ANCHO, ALTO, 0, ALTO]
    canvas.create_polygon(puntos, fill=C_TERRENO,
                          outline="#2a5a3a", width=1, tags="fondo")

def dibujar_plataforma(canvas):
    px, py, pw = PLAT_X, PLAT_Y, PLAT_W
    # Base
    canvas.create_rectangle(px - pw, py, px + pw, py + 8,
                             fill=C_PLAT, outline="", tags="fondo")
    # Luces
    for lx in [px - pw + 5, px, px + pw - 5]:
        canvas.create_oval(lx - 3, py - 4, lx + 3, py + 2,
                           fill="#ffff00", outline="", tags="fondo")
    # Poste
    canvas.create_rectangle(px - 2, py - 20, px + 2, py,
                             fill=C_PLAT, outline="", tags="fondo")
    canvas.create_text(px, py - 28, text="▼ ATERRIZA AQUÍ",
                       fill=C_PLAT, font=("Courier", 7, "bold"),
                       tags="fondo")

def dibujar_estrellas(canvas):
    for (sx, sy, sr) in estrellas:
        r = sr / 2
        canvas.create_oval(sx - r, sy - r, sx + r, sy + r,
                           fill=C_ESTRELLAS, outline="", tags="fondo")

def redibujar(canvas, poblacion, generacion, corriendo):
    canvas.delete("all")

    # Fondo
    canvas.create_rectangle(0, 0, ANCHO, ALTO, fill=BG, outline="")
    dibujar_estrellas(canvas)
    dibujar_terreno(canvas)
    dibujar_plataforma(canvas)

    # Simular y dibujar toda la población (gris semitransparente)
    for ind in poblacion:
        tray, *_ = simular(ind)
        if len(tray) > 1:
            for i in range(len(tray) - 1):
                x1, y1 = tray[i]
                x2, y2 = tray[i + 1]
                canvas.create_line(x1, y1, x2, y2,
                                   fill="#334455", width=1, tags="sim")

    # Dibujar el mejor
    mejor = max(poblacion, key=fitness)
    tray, fx, fy, vx, vy, choco = simular(mejor)
    fit_mejor = fitness(mejor)

    en_plataforma = (PLAT_X - PLAT_W <= fx <= PLAT_X + PLAT_W
                     and abs(fy - PLAT_Y) < 10)
    vel_impacto = math.hypot(vx, vy)

    # Trail del mejor
    if len(tray) > 1:
        for i in range(len(tray) - 1):
            x1, y1 = tray[i]
            x2, y2 = tray[i + 1]
            canvas.create_line(x1, y1, x2, y2,
                               fill=C_TRAIL, width=2, tags="sim")

    # Nave del mejor
    color_nave = C_MEJOR if en_plataforma else (C_CRASH if choco else C_NAVE)
    dibujar_nave(canvas, fx, fy, color=color_nave, size=12)

    # Punto de inicio
    canvas.create_oval(INICIO_X - 5, INICIO_Y - 5,
                       INICIO_X + 5, INICIO_Y + 5,
                       fill="#ffaa00", outline="", tags="sim")
    canvas.create_text(INICIO_X, INICIO_Y - 14,
                       text="INICIO", fill="#ffaa00",
                       font=("Courier", 7), tags="sim")

    # ── HUD ───────────────────────────────────────────────────────────
    # Panel superior
    canvas.create_rectangle(0, 0, ANCHO, 36,
                             fill="#0a0a20", outline="#1a1a40", tags="hud")

    canvas.create_text(14, 18, anchor="w",
                       text=f"GEN  {generacion:>4}",
                       fill=C_HUD, font=("Courier", 10, "bold"), tags="hud")

    canvas.create_text(160, 18, anchor="w",
                       text=f"FITNESS  {fit_mejor:>7.1f}",
                       fill=C_HUD, font=("Courier", 10, "bold"), tags="hud")

    canvas.create_text(360, 18, anchor="w",
                       text=f"VEL  {vel_impacto:>4.1f}",
                       fill=C_HUD, font=("Courier", 10, "bold"), tags="hud")

    estado = "✅ ATERRIZÓ" if en_plataforma else "🚀 VOLANDO"
    color_estado = C_MEJOR if en_plataforma else C_HUD
    canvas.create_text(ANCHO - 10, 18, anchor="e",
                       text=estado, fill=color_estado,
                       font=("Courier", 10, "bold"), tags="hud")

# ── LÓGICA PRINCIPAL ───────────────────────────────────────────────────
poblacion  = [crear_individuo() for _ in range(POBLACION)]
generacion = [0]
corriendo  = [False]
after_id   = [None]

def paso_evolucion():
    global poblacion
    if not corriendo[0]:
        return

    poblacion    = evolucionar_poblacion(poblacion)
    generacion[0] += 1
    redibujar(canvas, poblacion, generacion[0], corriendo[0])

    after_id[0] = root.after(80, paso_evolucion)

def iniciar():
    global poblacion
    if corriendo[0]:
        return
    corriendo[0]  = True
    btn_start.config(text="Evolucionando...", state="disabled",
                     bg="#334433")
    btn_stop.config(state="normal", bg="#aa3333")
    paso_evolucion()

def detener():
    corriendo[0] = False
    if after_id[0]:
        root.after_cancel(after_id[0])
    btn_start.config(text="▶  Iniciar", state="normal", bg="#1a5c2a")
    btn_stop.config(state="disabled", bg="#333")

def reiniciar():
    global poblacion
    detener()
    poblacion     = [crear_individuo() for _ in range(POBLACION)]
    generacion[0] = 0
    redibujar(canvas, poblacion, 0, False)

# ── UI ─────────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("🛸 Aterrizaje Nave Alienígena — Algoritmo Genético")
root.configure(bg="#0a0a1a")
root.resizable(False, False)

canvas = tk.Canvas(root, width=ANCHO, height=ALTO,
                   bg=BG, highlightthickness=0)
canvas.pack(padx=16, pady=(16, 8))

# Panel de botones
panel = tk.Frame(root, bg="#0a0a1a")
panel.pack(pady=(0, 16))

btn_start = tk.Button(panel, text="▶  Iniciar",
                       command=iniciar,
                       bg="#1a5c2a", fg="white",
                       activebackground="#2a7c3a",
                       activeforeground="white",
                       relief="flat", font=("Courier", 11, "bold"),
                       cursor="hand2", padx=20, pady=8)
btn_start.pack(side="left", padx=8)

btn_stop = tk.Button(panel, text="⏹  Detener",
                      command=detener,
                      bg="#333", fg="#888",
                      activebackground="#aa3333",
                      activeforeground="white",
                      relief="flat", font=("Courier", 11, "bold"),
                      cursor="hand2", padx=20, pady=8,
                      state="disabled")
btn_stop.pack(side="left", padx=8)

btn_reset = tk.Button(panel, text="↺  Reiniciar",
                       command=reiniciar,
                       bg="#1a1a3a", fg="#8888cc",
                       activebackground="#2a2a5a",
                       activeforeground="white",
                       relief="flat", font=("Courier", 11, "bold"),
                       cursor="hand2", padx=20, pady=8)
btn_reset.pack(side="left", padx=8)

# Leyenda
leyenda = tk.Frame(root, bg="#0a0a1a")
leyenda.pack(pady=(0, 12))

for color, texto in [(C_MEJOR, "● Mejor individuo"),
                      ("#334455", "● Población"),
                      (C_PLAT,   "● Plataforma"),
                      ("#ffaa00", "● Inicio")]:
    tk.Label(leyenda, text=texto, fg=color, bg="#0a0a1a",
             font=("Courier", 8)).pack(side="left", padx=10)

# Dibujo inicial
redibujar(canvas, poblacion, 0, False)

root.mainloop()
