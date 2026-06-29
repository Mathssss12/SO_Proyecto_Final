# ============================================================
#  gui.py
# ============================================================

import tkinter as tk
from estilos import COLOR_FONDO
from estados import AlgoritmoBalanceo
from sistema_de_matricula import SistemaDeMatricula
from pantalla_bienvenida import PantallaBienvenida
from pantalla_config import PantallaConfiguracion
from pantalla_capacidad import PantallaCapacidad
from pantalla_juego import PantallaJuego
from pantalla_felicitaciones import PantallaFelicitaciones
from pantalla_resultados import PantallaResultados

# Clase Aplicacion que maneja la ventana principal y la navegación entre pantallas.
class Aplicacion:

    # Inicializa la ventana principal, establece el título, tamaño y color de fondo.
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Simulador de Matrículas Universitarias")
        self.root.geometry("1100x720")
        self.root.minsize(900, 600)
        self.root.configure(bg=COLOR_FONDO)
        self.sistema = None
        self._pantalla_actual = None
        self._num_servidores  = 3
        self._algoritmo       = AlgoritmoBalanceo.LEAST_CONNECTIONS

    # Inicia la aplicación mostrando la pantalla de bienvenida y ejecutando el bucle principal de Tkinter.
    def iniciar(self):
        self._mostrar_bienvenida()
        self.root.mainloop()

    # Limpia la pantalla actual antes de mostrar una nueva.
    def _limpiar(self):
        if self._pantalla_actual:
            self._pantalla_actual.destroy()

    # Muestra la pantalla de bienvenida y permite al usuario elegir entre el modo tutorial o libre.
    def _mostrar_bienvenida(self):
        self._limpiar()
        self._pantalla_actual = PantallaBienvenida(self.root, self._rutear_modo)
        self._pantalla_actual.pack(fill="both", expand=True)

    # Rutea a la pantalla correspondiente según el modo elegido (tutorial o libre).
    def _rutear_modo(self, es_mision: bool):
        self._limpiar()
        if es_mision:
            self.sistema = SistemaDeMatricula(
                num_servidores=3,
                capacidad_por_servidor=1000,
                algoritmo=AlgoritmoBalanceo.LEAST_CONNECTIONS,
                modo_misiones=True
            )
            self._pantalla_actual = PantallaJuego(
                self.root, self.sistema, self._mostrar_felicitaciones
            )
            self._pantalla_actual.pack(fill="both", expand=True)
        else:
            self._mostrar_config()

    # Muestra la pantalla de configuración para que el usuario elija el tamaño de la infraestructura y el algoritmo de balanceo.
    def _mostrar_config(self):
        self._limpiar()
        self._pantalla_actual = PantallaConfiguracion(
            self.root, self._recibir_config
        )
        self._pantalla_actual.pack(fill="both", expand=True)

    # Recibe la configuración elegida por el usuario y muestra la pantalla de capacidad para que el usuario elija la capacidad de los servidores.
    def _recibir_config(self, num_servidores: int, algoritmo: AlgoritmoBalanceo):
        self._num_servidores = num_servidores
        self._algoritmo      = algoritmo
        self._mostrar_capacidad()

    # Muestra la pantalla de capacidad para que el usuario elija la capacidad de los servidores.
    def _mostrar_capacidad(self):
        self._limpiar()
        self._pantalla_actual = PantallaCapacidad(
            self.root,
            num_servidores=self._num_servidores,
            algoritmo=self._algoritmo,
            al_confirmar=self._iniciar_libre,
            al_volver=self._mostrar_config
        )
        self._pantalla_actual.pack(fill="both", expand=True)

    # Inicia el modo libre con la capacidad elegida por el usuario y muestra la pantalla de juego.
    def _iniciar_libre(self, capacidad: int):
        self.sistema = SistemaDeMatricula(
            self._num_servidores, capacidad, self._algoritmo, modo_misiones=False
        )
        self._limpiar()
        self._pantalla_actual = PantallaJuego(
            self.root, self.sistema, self._mostrar_resultados
        )
        self._pantalla_actual.pack(fill="both", expand=True)

    # Muestra la pantalla de felicitaciones al completar el tutorial y permite al usuario ver los resultados finales o volver al menú principal.
    def _mostrar_felicitaciones(self):
        """Solo para el tutorial: pantalla intermedia antes de resultados."""
        self._limpiar()
        self.sistema.estado_juego = "VICTORIA"
        self._pantalla_actual = PantallaFelicitaciones(
            self.root,
            al_resultados=self._mostrar_resultados,
            al_menu=self._mostrar_bienvenida
        )
        self._pantalla_actual.pack(fill="both", expand=True)

    # Muestra la pantalla de resultados finales y calificación al finalizar el juego, ya sea en modo tutorial o libre.
    def _mostrar_resultados(self):
        self._limpiar()
        self._pantalla_actual = PantallaResultados(
            self.root,
            self.sistema,
            al_salir=self.root.quit,
            al_menu=self._mostrar_bienvenida
        )
        self._pantalla_actual.pack(fill="both", expand=True)