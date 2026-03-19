import tkinter as tk
from tkinter import ttk
import random

# ── DATOS ──────────────────────────────────────────────────────────────
# Calorías por cada 100g (valores reales)
alimentos = {
    "concentrado": 320,
    "pollo":       165,
    "carne":       250,
    "pescado":     150
}

# Gramos por porción
gramos_porcion = {
    "concentrado": 30,
    "pollo":       50,
    "carne":       60,
    "pescado":     55
}

# Calorías por porción
cal_porcion = {
    a: round(alimentos[a] * gramos_porcion[a] / 100)
    for a in alimentos
}

# Qué alimentos van en cada comida
plan_comidas = {
    "Desayuno": ["concentrado", "pollo"],
    "Almuerzo": ["carne",       "pescado"],
    "Cena":     ["concentrado", "carne"]
}

emojis = {
    "concentrado": "🥣",
    "pollo":       "🍗",
    "carne":       "🥩",
    "pescado":     "🐟"
}

# Factores de actividad
factores_actividad = {
    "sedentario":  1.2,
    "normal":      1.4,
    "activo":      1.6,
    "muy activo":  1.8
}

# ── FÓRMULA TMR ────────────────────────────────────────────────────────
def calcular_tmr(peso, tipo, edad, actividad, objetivo):
    """
    TMR = 70 × peso^0.75  (fórmula estándar veterinaria)
    Se ajusta por: tipo, edad, actividad y objetivo
    """
    # Base metabólica
    tmr = 70 * (peso ** 0.75)

    # Ajuste por tipo
    if tipo == "gato":
        tmr *= 0.8

    # Ajuste por edad
    if edad < 1:
        tmr *= 2.0    # cachorro: necesita el doble
    elif edad <= 7:
        tmr *= 1.0    # adulto: sin cambio
    else:
        tmr *= 0.8    # senior: necesita menos

    # Ajuste por actividad
    tmr *= factores_actividad[actividad]

    # Ajuste por objetivo
    if objetivo == "subir":
        meta = tmr * 1.2
    elif objetivo == "bajar":
        meta = tmr * 0.8
    else:
        meta = tmr

    return round(tmr), round(meta)

# ── LÓGICA GENÉTICA ────────────────────────────────────────────────────
def crear_individuo():
    return {a: random.randint(1, 5) for a in alimentos}

def fitness(individuo, meta):
    total = sum(individuo[a] * cal_porcion[a] for a in alimentos)
    return abs(meta - total)

def seleccionar(poblacion, meta):
    return min(random.sample(poblacion, 3), key=lambda x: fitness(x, meta))

def cruzar(p1, p2):
    hijo = {}
    for a in alimentos:
        hijo[a] = p1[a] if random.random() > 0.5 else p2[a]
    return hijo

def mutar(ind):
    if random.random() < 0.2:
        a = random.choice(list(alimentos.keys()))
        ind[a] = random.randint(1, 5)
    return ind

def ejecutar_algoritmo(meta):
    poblacion = [crear_individuo() for _ in range(20)]
    for _ in range(50):
        nueva = []
        for _ in range(len(poblacion)):
            p1 = seleccionar(poblacion, meta)
            p2 = seleccionar(poblacion, meta)
            hijo = cruzar(p1, p2)
            hijo = mutar(hijo)
            nueva.append(hijo)
        poblacion = nueva
    return min(poblacion, key=lambda x: fitness(x, meta))

# ── INTERFAZ ───────────────────────────────────────────────────────────
root = tk.Tk()
root.title("🐾 Sistema Inteligente de Alimentación")
root.geometry("460x780")
root.configure(bg="#1e1e2e")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox",
                fieldbackground="#2a2a3e",
                background="#2a2a3e",
                foreground="white",
                arrowcolor="#a277ff",
                bordercolor="#3a3a5e",
                lightcolor="#3a3a5e",
                darkcolor="#3a3a5e",
                selectbackground="#a277ff",
                selectforeground="white",
                padding=5)
style.map("TCombobox",
          fieldbackground=[("readonly", "#2a2a3e")],
          foreground=[("readonly", "white")])

frame = tk.Frame(root, bg="#1e1e2e")
frame.pack(pady=20, padx=30, fill="both", expand=True)

# Título
tk.Label(frame,
         text="🐾 Alimentación Inteligente",
         font=("Arial", 16, "bold"),
         fg="#a277ff",
         bg="#1e1e2e").pack(pady=(0, 4))

tk.Label(frame,
         text="Algoritmo Genético para mascotas",
         font=("Arial", 9),
         fg="#6c6c8a",
         bg="#1e1e2e").pack(pady=(0, 16))

# ── Fila: tipo + edad ──────────────────────────────────────────────────
fila1 = tk.Frame(frame, bg="#1e1e2e")
fila1.pack(fill="x", pady=(0, 12))

col_tipo = tk.Frame(fila1, bg="#1e1e2e")
col_tipo.pack(side="left", expand=True, fill="x", padx=(0, 10))

tk.Label(col_tipo, text="Tipo de mascota:",
         fg="#c0c0d8", bg="#1e1e2e",
         font=("Arial", 10)).pack(anchor="w")

combo_tipo = ttk.Combobox(col_tipo, values=["perro", "gato"],
                           state="readonly")
combo_tipo.current(0)
combo_tipo.pack(fill="x", pady=(4, 0))

col_edad = tk.Frame(fila1, bg="#1e1e2e")
col_edad.pack(side="left", expand=True, fill="x")

tk.Label(col_edad, text="Edad (años):",
         fg="#c0c0d8", bg="#1e1e2e",
         font=("Arial", 10)).pack(anchor="w")

entry_edad = tk.Entry(col_edad,
                       bg="#2a2a3e", fg="white",
                       insertbackground="#a277ff",
                       relief="flat", font=("Arial", 11),
                       highlightthickness=1,
                       highlightbackground="#3a3a5e",
                       highlightcolor="#a277ff")
entry_edad.pack(fill="x", ipady=6, pady=(4, 0))

# ── Fila: peso + actividad ─────────────────────────────────────────────
fila2 = tk.Frame(frame, bg="#1e1e2e")
fila2.pack(fill="x", pady=(0, 12))

col_peso = tk.Frame(fila2, bg="#1e1e2e")
col_peso.pack(side="left", expand=True, fill="x", padx=(0, 10))

tk.Label(col_peso, text="Peso actual (kg):",
         fg="#c0c0d8", bg="#1e1e2e",
         font=("Arial", 10)).pack(anchor="w")

entry_peso = tk.Entry(col_peso,
                       bg="#2a2a3e", fg="white",
                       insertbackground="#a277ff",
                       relief="flat", font=("Arial", 11),
                       highlightthickness=1,
                       highlightbackground="#3a3a5e",
                       highlightcolor="#a277ff")
entry_peso.pack(fill="x", ipady=6, pady=(4, 0))

col_act = tk.Frame(fila2, bg="#1e1e2e")
col_act.pack(side="left", expand=True, fill="x")

tk.Label(col_act, text="Nivel de actividad:",
         fg="#c0c0d8", bg="#1e1e2e",
         font=("Arial", 10)).pack(anchor="w")

combo_actividad = ttk.Combobox(
    col_act,
    values=["sedentario", "normal", "activo", "muy activo"],
    state="readonly")
combo_actividad.current(1)
combo_actividad.pack(fill="x", pady=(4, 0))

# ── Objetivo ───────────────────────────────────────────────────────────
tk.Label(frame, text="Objetivo:",
         fg="#c0c0d8", bg="#1e1e2e",
         font=("Arial", 10)).pack(anchor="w")

combo_objetivo = ttk.Combobox(
    frame, values=["subir", "mantener", "bajar"], state="readonly")
combo_objetivo.current(1)
combo_objetivo.pack(fill="x", pady=(4, 20))

# Botón
tk.Button(frame,
          text="Generar plan diario",
          command=lambda: ejecutar(),
          bg="#a277ff", fg="white",
          activebackground="#7c55d4",
          activeforeground="white",
          relief="flat",
          font=("Arial", 11, "bold"),
          cursor="hand2",
          pady=10).pack(fill="x")

# Separador
tk.Frame(frame, bg="#3a3a5e", height=1).pack(fill="x", pady=16)

# Resultado
resultado = tk.StringVar()
tk.Label(frame,
         textvariable=resultado,
         wraplength=400,
         justify="left",
         fg="white",
         bg="#1e1e2e",
         font=("Courier", 9)).pack(anchor="w")

# ── EJECUTAR ───────────────────────────────────────────────────────────
def ejecutar():
    # Validar peso
    try:
        peso = float(entry_peso.get().replace(",", "."))
        if peso <= 0 or peso > 150:
            raise ValueError
    except ValueError:
        resultado.set("⚠️  Ingresa un peso válido (ej: 8.5)")
        return

    # Validar edad
    try:
        edad = float(entry_edad.get().replace(",", "."))
        if edad < 0 or edad > 25:
            raise ValueError
    except ValueError:
        resultado.set("⚠️  Ingresa una edad válida (ej: 3)")
        return

    tipo      = combo_tipo.get()
    actividad = combo_actividad.get()
    objetivo  = combo_objetivo.get()

    # Calcular TMR y meta
    tmr, meta = calcular_tmr(peso, tipo, edad, actividad, objetivo)

    # Calorías para cada objetivo (informativo)
    _, cal_subir    = calcular_tmr(peso, tipo, edad, actividad, "subir")
    _, cal_mantener = calcular_tmr(peso, tipo, edad, actividad, "mantener")
    _, cal_bajar    = calcular_tmr(peso, tipo, edad, actividad, "bajar")

    # Algoritmo genético
    mejor     = ejecutar_algoritmo(meta)
    total_cal = sum(mejor[a] * cal_porcion[a] for a in alimentos)

    # Etapa de vida
    if edad < 1:
        etapa = "cachorro"
    elif edad <= 7:
        etapa = "adulto"
    else:
        etapa = "senior"

    emoji_tipo = "🐶" if tipo == "perro" else "🐱"

    # ── CONSTRUIR RESULTADO ──────────────────────────────────────────
    texto  = f"{emoji_tipo} PERFIL DE TU MASCOTA\n"
    texto += "─" * 38 + "\n"
    texto += f"  Tipo        : {tipo.capitalize()}\n"
    texto += f"  Peso        : {peso} kg\n"
    texto += f"  Edad        : {edad} años ({etapa})\n"
    texto += f"  Actividad   : {actividad}\n"
    texto += f"  TMR base    : {tmr} kcal/día\n\n"

    texto += "📊 CALORÍAS SEGÚN OBJETIVO:\n"
    texto += f"  ⬆  Subir peso   →  {cal_subir} kcal/día\n"
    texto += f"  ⚖  Mantener     →  {cal_mantener} kcal/día\n"
    texto += f"  ⬇  Bajar peso   →  {cal_bajar} kcal/día\n"
    texto += f"\n  ✨ Elegiste: {objetivo.upper()} ({meta} kcal/día)\n"
    texto += "─" * 38 + "\n\n"

    texto += "🍽️  PLAN DIARIO:\n\n"

    for comida, ingredientes in plan_comidas.items():
        if comida == "Desayuno":
            icono = "🌅"
        elif comida == "Almuerzo":
            icono = "🌞"
        else:
            icono = "🌙"

        # Repartir la meta calórica en 3 comidas (40% - 35% - 25%)
        proporciones = {"Desayuno": 0.40, "Almuerzo": 0.35, "Cena": 0.25}
        meta_comida  = round(meta * proporciones[comida])

        cal_comida = 0
        lineas = []
        for a in ingredientes:
            porciones = max(mejor[a] // 2, 1)
            gramos    = porciones * gramos_porcion[a]
            calorias  = porciones * cal_porcion[a]
            cal_comida += calorias
            lineas.append(
                f"    {emojis[a]} {a.capitalize():<14} {gramos:>3}g  "
                f"({calorias} kcal)"
            )

        texto += f"{icono} {comida}  —  {cal_comida} kcal\n"
        texto += "\n".join(lineas) + "\n\n"

    texto += "─" * 38 + "\n"
    texto += f"  🎯 Meta calórica  : {meta} kcal\n"
    texto += f"  ✅ Total obtenido  : {total_cal} kcal\n"
    diferencia = abs(meta - total_cal)
    porcentaje = round((diferencia / meta) * 100, 1)
    texto += f"  📉 Diferencia      : {diferencia} kcal ({porcentaje}%)"

    resultado.set(texto)

root.mainloop()
