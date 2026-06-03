import tkinter as tk
from tkinter import messagebox
import random
import json

# =====================================================
# LOAD JSON
# =====================================================

with open("preguntas.json", "r", encoding="utf-8") as archivo:
    niveles_json = json.load(archivo)

niveles = {}

for clave, valor in niveles_json.items():
    niveles[int(clave)] = valor

# =====================================================
# VARIABLES
# =====================================================

nivel_actual = 1
niveles_desbloqueados = [1]
preguntas_actuales = []
indice_pregunta = 0
puntaje = 0
porcentaje_final = 0
temporizador_activo = False
after_id = None

# =====================================================
# COLORS
# =====================================================

COLOR_FONDO = "#e8f0fe"
COLOR_BLANCO = "#ffffff"
COLOR_AZUL = "#2563eb"
COLOR_AZUL_OSCURO = "#1e3a8a"
COLOR_VERDE = "#22c55e"
COLOR_ROJO = "#ef4444"
COLOR_TEXTO = "#111827"

# =====================================================
# FUNCTIONS
# =====================================================

def abrir_nivel(nivel):
    global nivel_actual

    nivel_actual = nivel
    datos = niveles[nivel]

    pantalla_menu.pack_forget()
    pantalla_instrucciones.pack(fill="both", expand=True)

    titulo_nivel.config(text=f"LEVEL {nivel} - {datos['nombre']}")

    texto_info = (
        f"{datos['descripcion']}\n\n"
        f"Questions: {datos['cantidad']}\n"
        f"Time per question: {datos['tiempo']} seconds\n"
        f"Minimum score: {datos['minimo']}%"
    )

    descripcion_nivel.config(text=texto_info)


def comenzar_nivel():
    global preguntas_actuales, indice_pregunta, puntaje

    datos = niveles[nivel_actual]

    preguntas_actuales = random.sample(
        datos['preguntas'],
        datos['cantidad']
    )

    indice_pregunta = 0
    puntaje = 0

    pantalla_instrucciones.pack_forget()
    pantalla_juego.pack(fill="both", expand=True)

    mostrar_pregunta()


def mostrar_pregunta():
    global tiempo_restante, temporizador_activo, after_id

    pregunta = preguntas_actuales[indice_pregunta]

    label_estado.config(
        text=f"Level {nivel_actual} | Question {indice_pregunta + 1}/{len(preguntas_actuales)}"
    )

    label_pregunta.config(text=pregunta['pregunta'])

    for i in range(4):
        botones[i].config(
            text=pregunta['opciones'][i],
            bg=COLOR_BLANCO,
            fg="black",
            state="normal"
        )

    label_resultado.config(text="")
    label_explicacion.config(text="")

    tiempo_restante = niveles[nivel_actual]['tiempo']

    temporizador_activo = True
    boton_siguiente.config(state="disabled")

    actualizar_tiempo()


def actualizar_tiempo():
    global tiempo_restante, temporizador_activo, after_id

    if not temporizador_activo:
        return

    label_tiempo.config(text=f"Time: {tiempo_restante}s")

    if tiempo_restante > 0:
        tiempo_restante -= 1
        after_id = ventana.after(1000, actualizar_tiempo)

    else:
        temporizador_activo = False
        bloquear_botones()

        label_resultado.config(
            text="Time's up",
            fg=COLOR_ROJO
        )

        pregunta = preguntas_actuales[indice_pregunta]

        for boton in botones:
            if boton["text"] == pregunta["respuesta"]:
                boton.config(bg=COLOR_VERDE, fg="white")


def bloquear_botones():
    for boton in botones:
        boton.config(state="disabled")


def verificar_respuesta(respuesta):
    global puntaje, temporizador_activo, after_id

    temporizador_activo = False

    if after_id:
        ventana.after_cancel(after_id)
        after_id = None

    pregunta = preguntas_actuales[indice_pregunta]
    respuesta_correcta = pregunta['respuesta']

    bloquear_botones()

    if respuesta == respuesta_correcta:
        puntaje += 1
        label_resultado.config(text="Correct!", fg=COLOR_VERDE)
    else:
        label_resultado.config(text="Incorrect", fg=COLOR_ROJO)

    for boton in botones:
        if boton["text"] == respuesta_correcta:
            boton.config(bg=COLOR_VERDE, fg="white")

        if boton["text"] == respuesta and respuesta != respuesta_correcta:
            boton.config(bg=COLOR_ROJO, fg="white")

    label_explicacion.config(text=pregunta['explicacion'])
    boton_siguiente.config(state="normal")


def siguiente_pregunta():
    global indice_pregunta, temporizador_activo, after_id

    temporizador_activo = False

    if after_id:
        ventana.after_cancel(after_id)
        after_id = None

    indice_pregunta += 1

    if indice_pregunta < len(preguntas_actuales):
        mostrar_pregunta()
    else:
        mostrar_resultados()


def mostrar_resultados():
    global porcentaje_final

    pantalla_juego.pack_forget()
    pantalla_resultados.pack(fill="both", expand=True)

    total = len(preguntas_actuales)

    porcentaje_final = round((puntaje / total) * 100)

    minimo = niveles[nivel_actual]['minimo']

    resultado_texto.config(
        text=(
            f"Correct: {puntaje}/{total}\n"
            f"Percentage: {porcentaje_final}%"
        )
    )

    if porcentaje_final >= minimo:
        mensaje = "Congratulations you completed the first phase!"

        siguiente = nivel_actual + 1

        if siguiente in niveles and siguiente not in niveles_desbloqueados:
            niveles_desbloqueados.append(siguiente)
            mensaje += f"\nYou unlocked Level {siguiente}"

        label_mensaje.config(text=mensaje, fg=COLOR_VERDE)

    else:
        label_mensaje.config(
            text=f"You need at least {minimo}% to advance.",
            fg=COLOR_ROJO
        )


def volver_menu():
    pantalla_resultados.pack_forget()
    actualizar_menu()
    pantalla_menu.pack(fill="both", expand=True)


def actualizar_menu():
    for widget in frame_niveles.winfo_children():
        widget.destroy()

    for nivel in niveles:
        desbloqueado = nivel in niveles_desbloqueados

        texto = f"Level {nivel} - {niveles[nivel]['nombre']}"

        if desbloqueado:
            texto += " ✅"
        else:
            texto += " 🔒"

        boton = tk.Button(
            frame_niveles,
            text=texto,
            font=("Segoe UI", 12, "bold"),
            width=30,
            height=2,
            bg=COLOR_AZUL if desbloqueado else "gray",
            fg="white",
            state="normal" if desbloqueado else "disabled",
            command=lambda n=nivel: abrir_nivel(n)
        )

        boton.pack(pady=10)


# =====================================================
# WINDOW
# =====================================================

ventana = tk.Tk()
ventana.title("LEARNING ENGLISH")
ventana.geometry("900x650")
ventana.config(bg=COLOR_FONDO)

# =====================================================
# MENU SCREEN
# =====================================================

pantalla_menu = tk.Frame(ventana, bg=COLOR_FONDO)
pantalla_menu.pack(fill="both", expand=True)

label_titulo = tk.Label(
    pantalla_menu,
    text="LEARNING ENGLISH",
    font=("Segoe UI", 30, "bold"),
    bg=COLOR_FONDO,
    fg=COLOR_AZUL_OSCURO
)
label_titulo.pack(pady=30)

label_sub = tk.Label(
    pantalla_menu,
    text="Select a level",
    font=("Segoe UI", 15),
    bg=COLOR_FONDO
)
label_sub.pack(pady=10)

frame_niveles = tk.Frame(pantalla_menu, bg=COLOR_FONDO)
frame_niveles.pack(pady=20)

# =====================================================
# INSTRUCTIONS SCREEN
# =====================================================

pantalla_instrucciones = tk.Frame(ventana, bg=COLOR_FONDO)

titulo_nivel = tk.Label(
    pantalla_instrucciones,
    text="",
    font=("Segoe UI", 26, "bold"),
    bg=COLOR_FONDO,
    fg=COLOR_AZUL_OSCURO
)
titulo_nivel.pack(pady=30)

descripcion_nivel = tk.Label(
    pantalla_instrucciones,
    text="",
    font=("Segoe UI", 14),
    bg=COLOR_FONDO,
    fg=COLOR_TEXTO,
    justify="center"
)
descripcion_nivel.pack(pady=20)

boton_comenzar = tk.Button(
    pantalla_instrucciones,
    text="START LEVEL",
    font=("Segoe UI", 14, "bold"),
    bg=COLOR_VERDE,
    fg="white",
    width=20,
    height=2,
    command=comenzar_nivel
)
boton_comenzar.pack(pady=20)

# =====================================================
# GAME SCREEN
# =====================================================

pantalla_juego = tk.Frame(ventana, bg=COLOR_FONDO)

label_estado = tk.Label(
    pantalla_juego,
    text="",
    font=("Segoe UI", 12, "bold"),
    bg=COLOR_FONDO,
    fg=COLOR_AZUL_OSCURO
)
label_estado.pack(pady=10)

label_tiempo = tk.Label(
    pantalla_juego,
    text="",
    font=("Segoe UI", 12, "bold"),
    bg=COLOR_FONDO,
    fg=COLOR_ROJO
)
label_tiempo.pack(pady=5)

label_pregunta = tk.Label(
    pantalla_juego,
    text="",
    font=("Segoe UI", 18, "bold"),
    bg=COLOR_FONDO,
    wraplength=700,
    justify="center"
)
label_pregunta.pack(pady=25)

botones = []

for i in range(4):
    boton = tk.Button(
        pantalla_juego,
        text="",
        font=("Segoe UI", 12),
        width=50,
        height=2,
        bg=COLOR_BLANCO,
        command=lambda i=i: verificar_respuesta(botones[i]['text'])
    )
    boton.pack(pady=8)
    botones.append(boton)

label_resultado = tk.Label(
    pantalla_juego,
    text="",
    font=("Segoe UI", 14, "bold"),
    bg=COLOR_FONDO
)
label_resultado.pack(pady=10)

label_explicacion = tk.Label(
    pantalla_juego,
    text="",
    font=("Segoe UI", 12),
    bg=COLOR_FONDO,
    wraplength=700,
    justify="center"
)
label_explicacion.pack(pady=10)

boton_siguiente = tk.Button(
    pantalla_juego,
    text="Next",
    font=("Segoe UI", 12, "bold"),
    bg=COLOR_AZUL,
    fg="white",
    width=20,
    command=siguiente_pregunta
)
boton_siguiente.pack(pady=20)

# =====================================================
# RESULTS SCREEN
# =====================================================

pantalla_resultados = tk.Frame(ventana, bg=COLOR_FONDO)

label_final = tk.Label(
    pantalla_resultados,
    text="FINAL RESULT",
    font=("Segoe UI", 28, "bold"),
    bg=COLOR_FONDO,
    fg=COLOR_AZUL_OSCURO
)
label_final.pack(pady=30)

resultado_texto = tk.Label(
    pantalla_resultados,
    text="",
    font=("Segoe UI", 18),
    bg=COLOR_FONDO
)
resultado_texto.pack(pady=20)

label_mensaje = tk.Label(
    pantalla_resultados,
    text="",
    font=("Segoe UI", 14, "bold"),
    bg=COLOR_FONDO
)
label_mensaje.pack(pady=20)

boton_menu = tk.Button(
    pantalla_resultados,
    text="Back to menu",
    font=("Segoe UI", 12, "bold"),
    bg=COLOR_AZUL,
    fg="white",
    width=20,
    command=volver_menu
)
boton_menu.pack(pady=20)

# =====================================================
# START
# =====================================================

actualizar_menu()
ventana.mainloop()
