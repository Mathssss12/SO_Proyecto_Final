# ============================================================
#  pantalla_capacidad.py
# ============================================================

import tkinter as tk
from estilos import (
    COLOR_FONDO, COLOR_PANEL, COLOR_ACENTO, COLOR_AMARILLO,
    COLOR_ROJO, COLOR_VERDE, COLOR_BORDE, COLOR_TEXTO,
    COLOR_TEXTO_SUAVE, COLOR_BOTON,
    FUENTE_TITULO, FUENTE_SUBTIT, FUENTE_NORMAL, FUENTE_PEQUEÑA
)
from componentes import BotonJuego


# Descripción dinámica según capacidad elegida
def _descripcion_capacidad(valor: int) -> tuple:
    """Retorna (texto, color) según el valor de capacidad."""
    if valor <= 500:
        return "⚠️  Lento — necesitarás muchas rondas para llegar a la meta.", COLOR_ROJO
    elif valor <= 1000:
        return "✅  Normal — recomendado para principiantes.", COLOR_AMARILLO
    elif valor <= 2000:
        return "⚡  Rápido — el juego avanza bastante rápido.", COLOR_VERDE
    else:
        return "🚀  Muy rápido — podrás ganar en pocas olas.", COLOR_VERDE

# Clase que representa la pantalla de configuración de capacidad de servidores,
#  donde el usuario puede elegir cuántos estudiantes puede atender cada servidor al mismo tiempo.
class PantallaCapacidad(tk.Frame):

    # Inicializa la pantalla de capacidad con el contenedor padre, el número de servidores, el algoritmo de balanceo, y las funciones de callback al confirmar o volver.
    def __init__(self, parent, num_servidores: int, algoritmo, al_confirmar, al_volver):
        super().__init__(parent, bg=COLOR_FONDO)
        self.num_servidores = num_servidores
        self.algoritmo      = algoritmo
        self.al_confirmar   = al_confirmar
        self.al_volver      = al_volver
        self.var_capacidad  = tk.IntVar(value=1000)
        self._construir()

    # Construye la interfaz de la pantalla de capacidad, mostrando un slider para elegir la capacidad por servidor, una tabla de referencia y un resumen de la configuración actual.
    def _construir(self):
        tk.Label(
            self, text="⚙️  PASO 2 DE 2 — CAPACIDAD DE TUS SERVIDORES",
            font=FUENTE_TITULO, bg=COLOR_FONDO, fg=COLOR_ACENTO
        ).pack(pady=(40, 4))

        tk.Label(
            self,
            text="¿Cuántos estudiantes puede atender cada servidor al mismo tiempo?\n"
                 "Más capacidad = el juego avanza más rápido y es más fácil de ganar.",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE,
            justify="center"
        ).pack(pady=(0, 30))

        # Panel central
        panel = tk.Frame(self, bg=COLOR_PANEL)
        panel.pack(padx=100, fill="x")
        tk.Frame(panel, bg=COLOR_AMARILLO, height=2).pack(fill="x")

        tk.Label(
            panel, text="📦  CAPACIDAD POR SERVIDOR",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_AMARILLO, pady=12
        ).pack()

        # Tabla de referencia
        tabla = tk.Frame(panel, bg=COLOR_PANEL)
        tabla.pack(padx=30, pady=(0, 16))

        for valor, desc, color in [
            (500,  "Lento    — el juego tardará muchas rondas",    COLOR_ROJO),
            (1000, "Normal   — recomendado para principiantes",    COLOR_AMARILLO),
            (2000, "Rápido   — el juego avanza más rápido",        COLOR_VERDE),
            (3000, "Muy rápido — fácil de ganar en pocas olas",   COLOR_VERDE),
        ]:
            fila = tk.Frame(tabla, bg=COLOR_PANEL)
            fila.pack(fill="x", pady=3)

            tk.Label(
                fila,
                text=f"  {valor:,} estudiantes/servidor",
                font=FUENTE_NORMAL, bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE,
                width=28, anchor="w"
            ).pack(side="left")

            tk.Label(
                fila, text=f"→  {desc}",
                font=FUENTE_NORMAL, bg=COLOR_PANEL, fg=color
            ).pack(side="left")

        tk.Frame(panel, bg=COLOR_BORDE, height=1).pack(fill="x", padx=20, pady=(8, 0))

        # Slider
        slider_frame = tk.Frame(panel, bg=COLOR_PANEL)
        slider_frame.pack(fill="x", padx=30, pady=20)

        self.lbl_valor = tk.Label(
            slider_frame, text="1,000",
            font=("Courier New", 36, "bold"),
            bg=COLOR_PANEL, fg=COLOR_AMARILLO
        )
        self.lbl_valor.pack()

        tk.Label(
            slider_frame, text="estudiantes por servidor",
            font=FUENTE_PEQUEÑA, bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE
        ).pack()

        tk.Scale(
            slider_frame,
            from_=500, to=3000, resolution=500,
            orient="horizontal",
            variable=self.var_capacidad,
            command=self._actualizar,
            bg=COLOR_PANEL, fg=COLOR_TEXTO,
            troughcolor=COLOR_BORDE,
            highlightthickness=0,
            activebackground=COLOR_AMARILLO,
            length=500
        ).pack(pady=10)

        # Descripción dinámica
        self.lbl_desc = tk.Label(
            panel, text="✅  Normal — recomendado para principiantes.",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_AMARILLO,
            pady=10
        )
        self.lbl_desc.pack()

        tk.Frame(panel, bg=COLOR_AMARILLO, height=2).pack(fill="x")

        # Resumen de configuración
        self.lbl_resumen = tk.Label(
            self,
            text=self._texto_resumen(1000),
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE,
            justify="center", pady=16
        )
        self.lbl_resumen.pack()

        # Botones
        botones = tk.Frame(self, bg=COLOR_FONDO)
        botones.pack(pady=10)

        BotonJuego(
            botones, texto="◀️  VOLVER",
            comando=self.al_volver,
            color_acento=COLOR_TEXTO_SUAVE
        ).pack(side="left", padx=10)

        BotonJuego(
            botones, texto="✅  CONFIRMAR Y COMENZAR",
            comando=self._confirmar,
            color_acento=COLOR_VERDE
        ).pack(side="left", padx=10)

    # Actualiza la descripción y el resumen según el valor del slider.
    def _actualizar(self, val):
        v = int(float(val))
        desc, color = _descripcion_capacidad(v)

        self.lbl_valor.configure(text=f"{v:,}", fg=color)
        self.lbl_desc.configure(text=desc, fg=color)
        self.lbl_resumen.configure(text=self._texto_resumen(v))
    # Retorna un texto resumen de la configuración actual según la capacidad elegida.
    def _texto_resumen(self, capacidad: int) -> str:
        total = self.num_servidores * capacidad
        return (
            f"Con tu configuración actual: {self.num_servidores} servidor(es) "
            f"× {capacidad:,} estudiantes = {total:,} conexiones simultáneas posibles."
        )
    # Confirma la selección de capacidad y llama a la función de callback correspondiente.
    def _confirmar(self):
        self.al_confirmar(self.var_capacidad.get())