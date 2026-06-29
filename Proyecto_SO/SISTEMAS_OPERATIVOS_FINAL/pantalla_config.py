# ============================================================
#  pantalla_config.py
#  Pantalla 1 de configuración tamaño e infraestructura
# ============================================================

import tkinter as tk
from estilos import (
    COLOR_FONDO, COLOR_PANEL, COLOR_ACENTO, COLOR_AMARILLO,
    COLOR_ROJO, COLOR_VERDE, COLOR_BORDE, COLOR_TEXTO,
    COLOR_TEXTO_SUAVE, COLOR_BOTON, COLOR_BOTON_HOVER,
    FUENTE_TITULO, FUENTE_SUBTIT, FUENTE_NORMAL, FUENTE_PEQUEÑA
)
from componentes import BotonJuego
from estados import AlgoritmoBalanceo


INFRA_OPCIONES = {
    "pequeña": {
        "servidores": 1,
        "label":      "🏠  PEQUEÑA",
        "desc":       "1 servidor — igual al sistema original\nSin protección ante fallos\n⚠️  Difícil de ganar",
        "color":      COLOR_ROJO,
    },
    "media": {
        "servidores": 3,
        "label":      "🏢  MEDIA",
        "desc":       "3 servidores — protección básica\nSi uno falla, los otros siguen\n✅  Recomendado para principiantes",
        "color":      COLOR_AMARILLO,
    },
    "grande": {
        "servidores": 5,
        "label":      "🏙️  GRANDE",
        "desc":       "5 servidores — máxima protección\nMuy difícil que todo colapse\n✅  Más fácil de ganar",
        "color":      COLOR_VERDE,
    },
}

#class PantallaConfiguracion(tk.Frame):
class PantallaConfiguracion(tk.Frame):
    # Inicializa la pantalla de configuración con el contenedor padre y 
    # la función de callback al continuar.
    def __init__(self, parent, al_continuar):
        super().__init__(parent, bg=COLOR_FONDO)
        self.al_continuar  = al_continuar
        self.var_infra     = tk.StringVar(value="media")
        self.var_algoritmo = tk.StringVar(value="2")
        self._construir()
    
    # Construye la interfaz de la pantalla de configuración, 
    # mostrando opciones para elegir el tamaño del sistema y el algoritmo de balanceo.
    def _construir(self):
        tk.Label(
            self, text="⚙️  PASO 1 DE 2 — CONFIGURA TU INFRAESTRUCTURA",
            font=FUENTE_TITULO, bg=COLOR_FONDO, fg=COLOR_ACENTO
        ).pack(pady=(30, 4))

        tk.Label(
            self,
            text="Elige el tamaño de tu sistema y cómo quieres repartir el trabajo entre servidores.",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE
        ).pack(pady=(0, 20))

        contenedor = tk.Frame(self, bg=COLOR_FONDO)
        contenedor.pack(fill="both", expand=True, padx=40)

        izq = tk.Frame(contenedor, bg=COLOR_FONDO)
        izq.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self._panel_infra(izq)

        der = tk.Frame(contenedor, bg=COLOR_FONDO)
        der.pack(side="left", fill="both", expand=True, padx=(10, 0))
        self._panel_algoritmo(der)

        BotonJuego(
            self, texto="➡️  SIGUIENTE — CONFIGURAR CAPACIDAD",
            comando=self._continuar, color_acento=COLOR_VERDE
        ).pack(pady=24)

    # Construye el panel de opciones de infraestructura,
    #  mostrando las diferentes configuraciones disponibles y sus descripciones.
    def _panel_infra(self, parent):
        panel = tk.Frame(parent, bg=COLOR_PANEL)
        panel.pack(fill="both", expand=True)
        tk.Frame(panel, bg=COLOR_ACENTO, height=2).pack(fill="x")

        tk.Label(
            panel, text="🖥️  ¿QUÉ TAN GRANDE ES TU SISTEMA?",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_ACENTO, pady=10
        ).pack()

        tk.Label(
            panel,
            text="Un sistema más grande aguanta más estudiantes\npero en la vida real también cuesta más.",
            font=FUENTE_PEQUEÑA, bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE,
            justify="center"
        ).pack(pady=(0, 10))

        for clave, datos in INFRA_OPCIONES.items():
            f = tk.Frame(panel, bg=COLOR_BOTON, cursor="hand2")
            f.pack(fill="x", padx=12, pady=5)

            tk.Radiobutton(
                f,
                text=datos["label"],
                variable=self.var_infra,
                value=clave,
                font=FUENTE_SUBTIT,
                bg=COLOR_BOTON, fg=datos["color"],
                selectcolor=COLOR_BORDE,
                activebackground=COLOR_BOTON_HOVER,
                activeforeground=datos["color"],
                anchor="w"
            ).pack(fill="x", padx=10, pady=(8, 0))

            tk.Label(
                f, text=datos["desc"],
                font=FUENTE_PEQUEÑA,
                bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE,
                justify="left", padx=30
            ).pack(anchor="w", pady=(2, 8))

    # Construye el panel de opciones de algoritmo de balanceo,
    def _panel_algoritmo(self, parent):
        panel = tk.Frame(parent, bg=COLOR_PANEL)
        panel.pack(fill="both", expand=True)
        tk.Frame(panel, bg=COLOR_AMARILLO, height=2).pack(fill="x")

        tk.Label(
            panel, text="🔀  ¿CÓMO REPARTES EL TRABAJO?",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_AMARILLO, pady=10
        ).pack()

        tk.Label(
            panel,
            text="Cuando llegan estudiantes al portal, el sistema\ndecide a qué servidor mandar a cada uno.",
            font=FUENTE_PEQUEÑA, bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE,
            justify="center"
        ).pack(pady=(0, 10))

        for valor, nombre, desc in [
            ("1", "🔄  Round Robin",
             "Turno rotativo — uno para cada servidor.\nEquitativo y simple.\nBueno cuando todos tus servidores son iguales."),
            ("2", "⚡  Least Connections",
             "Al que tenga menos estudiantes en ese momento.\nMás inteligente que el turno rotativo.\n✅  El mejor para matrículas."),
            ("3", "⚖️  Weighted Round Robin",
             "Turno rotativo pero con preferencia.\nLos servidores más potentes reciben más.\nBueno cuando tus servidores son distintos."),
        ]:
            f = tk.Frame(panel, bg=COLOR_BOTON, cursor="hand2")
            f.pack(fill="x", padx=12, pady=5)

            tk.Radiobutton(
                f, text=nombre,
                variable=self.var_algoritmo, value=valor,
                font=FUENTE_SUBTIT,
                bg=COLOR_BOTON, fg=COLOR_TEXTO,
                selectcolor=COLOR_BORDE,
                activebackground=COLOR_BOTON_HOVER,
                activeforeground=COLOR_ACENTO,
                anchor="w"
            ).pack(fill="x", padx=10, pady=(8, 0))

            tk.Label(
                f, text=desc,
                font=FUENTE_PEQUEÑA,
                bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE,
                justify="left", padx=30
            ).pack(anchor="w", pady=(2, 8))

    # Confirma la selección de infraestructura y algoritmo, y
    #  llama a la función de callback correspondiente.
    def _continuar(self):
        infra  = INFRA_OPCIONES[self.var_infra.get()]
        alg_map = {
            "1": AlgoritmoBalanceo.ROUND_ROBIN,
            "2": AlgoritmoBalanceo.LEAST_CONNECTIONS,
            "3": AlgoritmoBalanceo.WEIGHTED_ROUND_ROBIN
        }
        self.al_continuar(
            infra["servidores"],
            alg_map[self.var_algoritmo.get()]
        )