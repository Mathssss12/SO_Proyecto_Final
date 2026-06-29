# ============================================================
#  pantalla_felicitaciones.py
#  Pantalla de felicitaciones al completar el tutorial
# ============================================================

import tkinter as tk
from estilos import (
    COLOR_FONDO, COLOR_PANEL, COLOR_ACENTO, COLOR_AMARILLO,
    COLOR_VERDE, COLOR_BORDE, COLOR_TEXTO, COLOR_TEXTO_SUAVE,
    FUENTE_TITULO, FUENTE_SUBTIT, FUENTE_NORMAL, FUENTE_PEQUEÑA
)
from componentes import BotonJuego

#Clase que representa la pantalla de felicitaciones al completar el tutorial del simulador de matrículas.
class PantallaFelicitaciones(tk.Frame):

    # Inicializa la pantalla de felicitaciones con el contenedor padre 
    # y las funciones de callback para ver resultados o volver al menú.
    def __init__(self, parent, al_resultados, al_menu):
        super().__init__(parent, bg=COLOR_FONDO)
        self.al_resultados = al_resultados
        self.al_menu       = al_menu
        self._construir()

    # Construye la interfaz de la pantalla de felicitaciones,
    #  mostrando un mensaje de éxito, lo aprendido en el tutorial y opciones para ver la puntuación o volver al menú.
    def _construir(self):
        tk.Frame(self, bg=COLOR_VERDE, height=4).pack(fill="x")

        tk.Label(
            self, text="🎉",
            font=("Courier New", 64),
            bg=COLOR_FONDO, fg=COLOR_VERDE
        ).pack(pady=(30, 0))

        tk.Label(
            self, text="¡FELICITACIONES!",
            font=("Courier New", 28, "bold"),
            bg=COLOR_FONDO, fg=COLOR_VERDE
        ).pack(pady=(8, 4))

        tk.Label(
            self, text="Completaste el tutorial del Simulador de Matrículas.",
            font=FUENTE_SUBTIT,
            bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE
        ).pack()

        # Panel de lo aprendido
        panel = tk.Frame(self, bg=COLOR_PANEL)
        panel.pack(padx=100, pady=30, fill="x")
        tk.Frame(panel, bg=COLOR_VERDE, height=2).pack(fill="x")

        tk.Label(
            panel, text="🎓  LO QUE APRENDISTE EN ESTE TUTORIAL",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_ACENTO, pady=12
        ).pack()

        aprendizajes = [
            ("✅", "Enviar olas de estudiantes",
             "Simulaste cómo miles de estudiantes llegan al portal al mismo tiempo."),
            ("✅", "Liberar espacio en servidores",
             "Aprendiste que los estudiantes que terminan dejan espacio para los demás."),
            ("✅", "Atender la cola de espera",
             "Viste cómo los estudiantes que esperan pueden ser atendidos cuando hay espacio."),
            ("✅", "Provocar y reparar fallos",
             "Comprendiste que los sistemas fallan y que la redundancia los mantiene vivos."),
        ]

        for icono, titulo, desc in aprendizajes:
            fila = tk.Frame(panel, bg=COLOR_PANEL)
            fila.pack(fill="x", padx=30, pady=6)

            tk.Label(
                fila, text=icono,
                font=FUENTE_SUBTIT,
                bg=COLOR_PANEL, fg=COLOR_VERDE
            ).pack(side="left", padx=(0, 10))

            col = tk.Frame(fila, bg=COLOR_PANEL)
            col.pack(side="left", fill="x", expand=True)

            tk.Label(
                col, text=titulo,
                font=FUENTE_SUBTIT,
                bg=COLOR_PANEL, fg=COLOR_TEXTO,
                anchor="w"
            ).pack(fill="x")

            tk.Label(
                col, text=desc,
                font=FUENTE_PEQUEÑA,
                bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE,
                anchor="w", justify="left"
            ).pack(fill="x")

        tk.Frame(panel, bg=COLOR_VERDE, height=2).pack(fill="x", pady=(10, 0))

        tk.Label(
            self,
            text="¿Qué querés hacer ahora?",
            font=FUENTE_NORMAL,
            bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE,
            pady=16
        ).pack()

        botones = tk.Frame(self, bg=COLOR_FONDO)
        botones.pack(pady=10)

        BotonJuego(
            botones,
            texto="📊  VER MI PUNTUACIÓN",
            comando=self.al_resultados,
            color_acento=COLOR_ACENTO
        ).pack(side="left", padx=15)

        BotonJuego(
            botones,
            texto="🏠  VOLVER AL MENÚ",
            comando=self.al_menu,
            color_acento=COLOR_TEXTO_SUAVE
        ).pack(side="left", padx=15)