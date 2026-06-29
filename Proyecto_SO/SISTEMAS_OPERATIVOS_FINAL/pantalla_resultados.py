# ============================================================
#  pantalla_resultados.py
#  Pantalla de resultados finales y calificación
# ============================================================

import tkinter as tk
from estilos import (
    COLOR_FONDO, COLOR_PANEL, COLOR_ACENTO, COLOR_AMARILLO,
    COLOR_VERDE, COLOR_BORDE, COLOR_ROJO, COLOR_TEXTO,
    COLOR_TEXTO_SUAVE, FUENTE_SUBTIT, FUENTE_NORMAL, FUENTE_PEQUEÑA
)
from componentes import BotonJuego
from estados import EstadoServidor
from sistema_de_matricula import SistemaDeMatricula

#Clase que representa la pantalla de resultados finales del simulador de matrículas, 
# mostrando la calificación obtenida, estadísticas y retroalimentación.
class PantallaResultados(tk.Frame):

    # Inicializa la pantalla de resultados con el contenedor padre, 
    # el sistema de matrícula y las funciones de callback para salir o volver al menú.
    def __init__(self, parent, sistema: SistemaDeMatricula, al_salir, al_menu):
        super().__init__(parent, bg=COLOR_FONDO)
        self.sistema  = sistema
        self.al_salir = al_salir
        self.al_menu  = al_menu
        self._construir()

    # Construye la interfaz de la pantalla de resultados,
    #  mostrando la calificación final, estadísticas del juego y retroalimentación sobre el desempeño.
    def _construir(self):
        redir    = self.sistema.balanceador.peticiones_redirigidas
        rechaz   = self.sistema.balanceador.peticiones_rechazadas
        total    = self.sistema.TOTAL_ESTUDIANTES
        tasa     = self.sistema.porcentaje_matriculados
        caidos   = sum(1 for s in self.sistema.servidores if s.estado == EstadoServidor.CAIDO)
        meta_pct = self.sistema.META_PORCENTAJE

        # ── Calificación ──────────────────────────────────────
        if self.sistema.gestor_misiones.activo:
            if self.sistema.estado_juego == "VICTORIA":
                emoji        = "🏆"
                calificacion = "🏆  MISIONES COMPLETADAS"
                color_cal    = COLOR_VERDE
                mensaje_cal  = "¡Completaste el tutorial exitosamente!\nYa conoces cómo funciona la infraestructura."
            else:
                emoji        = "💀"
                calificacion = "💀  SISTEMA COLAPSADO"
                color_cal    = COLOR_ROJO
                mensaje_cal  = "Todos los servidores cayeron.\nEl sistema no pudo sostener la carga."
        else:
            if self.sistema.estado_juego == "DERROTA":
                emoji        = "💀"
                calificacion = "💀  DERROTA"
                color_cal    = COLOR_ROJO
                ultimos      = " ".join(self.sistema.log_eventos[-5:]).lower()
                if "cola" in ultimos and "tiempo" in ultimos:
                    mensaje_cal = (
                        "La cola de espera no fue atendida a tiempo.\n"
                        "Los estudiantes abandonaron el portal.\n"
                        "Recordá: tenés 30 segundos para atender la cola."
                    )
                else:
                    mensaje_cal = (
                        "Todos los servidores cayeron al mismo tiempo.\n"
                        "El sistema colapsó completamente.\n"
                        "Repará los servidores caídos rápidamente."
                    )
            elif caidos == 0 and tasa >= meta_pct:
                emoji        = "🏆"
                calificacion = "🏆  INFRAESTRUCTURA PERFECTA"
                color_cal    = COLOR_VERDE
                mensaje_cal  = f"¡Lograste matricular el {tasa:.1f}% de los estudiantes!\nAlta disponibilidad total conseguida."
            elif tasa >= meta_pct:
                emoji        = "🥇"
                calificacion = "🥇  META ALCANZADA"
                color_cal    = COLOR_VERDE
                mensaje_cal  = f"Matriculaste el {tasa:.1f}% superando la meta del {meta_pct}%.\nBuen manejo de la infraestructura."
            elif tasa >= meta_pct * 0.75:
                emoji        = "🥈"
                calificacion = "🥈  CERCA DE LA META"
                color_cal    = COLOR_AMARILLO
                mensaje_cal  = f"Llegaste al {tasa:.1f}%, necesitabas {meta_pct}%.\nFaltó un poco más de capacidad."
            elif tasa >= meta_pct * 0.50:
                emoji        = "🥉"
                calificacion = "🥉  DEFICIENTE"
                color_cal    = COLOR_AMARILLO
                mensaje_cal  = f"Solo el {tasa:.1f}% fue atendido.\nEl sistema colapsó bajo la demanda real."
            else:
                emoji        = "💀"
                calificacion = "💀  COLAPSO TOTAL"
                color_cal    = COLOR_ROJO
                mensaje_cal  = f"Solo el {tasa:.1f}% fue atendido.\nIgual que el escenario original sin infraestructura."

        # ── Cabecera ──────────────────────────────────────────
        tk.Frame(self, bg=color_cal, height=4).pack(fill="x")

        tk.Label(self, text=emoji, font=("Courier New", 52),
                 bg=COLOR_FONDO, fg=color_cal).pack(pady=(20, 0))
        tk.Label(self, text="RESULTADO FINAL", font=("Courier New", 11),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE).pack()
        tk.Label(self, text=calificacion, font=("Courier New", 20, "bold"),
                 bg=COLOR_FONDO, fg=color_cal).pack(pady=(4, 6))
        tk.Label(self, text=mensaje_cal, font=FUENTE_NORMAL,
                 bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE, justify="center").pack(pady=(0, 10))

        # ── Estadísticas ──────────────────────────────────────
        stats = tk.Frame(self, bg=COLOR_PANEL)
        stats.pack(padx=60, pady=(0, 8), fill="x")
        tk.Frame(stats, bg=color_cal, height=2).pack(fill="x")

        tk.Label(stats, text="RESUMEN DE TU SIMULACIÓN",
                 font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_ACENTO, pady=8).pack()

        datos = [
            ("Total de estudiantes (real)",  f"{total:,}",                          COLOR_TEXTO),
            ("Estudiantes matriculados",      f"{redir:,}  ({tasa:.1f}%)",           COLOR_VERDE if tasa >= meta_pct else (COLOR_AMARILLO if tasa >= meta_pct * 0.6 else COLOR_ROJO)),
            ("Meta requerida",               f"{self.sistema.META_MATRICULADOS:,}  ({meta_pct}%)", COLOR_ACENTO),
            ("Estudiantes rechazados",        f"{rechaz:,}",                         COLOR_ROJO if rechaz > 0 else COLOR_VERDE),
            ("Aún en cola de espera",         f"{len(self.sistema.cola_espera):,}",  COLOR_AMARILLO if self.sistema.cola_espera else COLOR_VERDE),
            ("Servidores caídos al final",    str(caidos),                           COLOR_ROJO if caidos > 0 else COLOR_VERDE),
            ("Algoritmo utilizado",           self.sistema.balanceador.algoritmo.value, COLOR_ACENTO),
        ]

        for etiqueta, valor, color in datos:
            fila = tk.Frame(stats, bg=COLOR_PANEL)
            fila.pack(fill="x", padx=20, pady=2)
            tk.Label(fila, text=etiqueta + ":", font=FUENTE_NORMAL,
                     bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE, width=30, anchor="w").pack(side="left")
            tk.Label(fila, text=valor, font=FUENTE_SUBTIT,
                     bg=COLOR_PANEL, fg=color).pack(side="left")

        # ── Retroalimentación ─────────────────────────────────
        tk.Frame(stats, bg=COLOR_BORDE, height=1).pack(fill="x", pady=(8, 0))
        tk.Label(stats, text="💡  LO QUE APRENDISTE HOY",
                 font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_AMARILLO, pady=6).pack()

        for c in self._generar_conclusiones(tasa, caidos, rechaz, meta_pct):
            tk.Label(stats, text=c, font=FUENTE_PEQUEÑA,
                     bg=COLOR_PANEL, fg=COLOR_TEXTO, anchor="w", justify="left").pack(fill="x", padx=20, pady=1)

        tk.Frame(stats, bg=color_cal, height=2).pack(fill="x", pady=(8, 0))

        # ── Botones ───────────────────────────────────────────
        botones = tk.Frame(self, bg=COLOR_FONDO)
        botones.pack(pady=16)

        BotonJuego(
            botones, "🏠  VOLVER AL MENÚ",
            self.al_menu, color_acento=COLOR_ACENTO
        ).pack(side="left", padx=20)

        BotonJuego(
            botones, "🚪  SALIR DEL JUEGO",
            self.al_salir, color_acento=COLOR_TEXTO_SUAVE
        ).pack(side="left", padx=20)

    # Genera conclusiones y retroalimentación basada en el desempeño del jugador,
    def _generar_conclusiones(self, tasa, caidos, rechazados, meta_pct):
        conclusiones = []

        if self.sistema.estado_juego == "DERROTA" and not self.sistema.gestor_misiones.activo:
            conclusiones.append("❌  La derrota ocurrió antes de alcanzar la meta.")
            conclusiones.append("💡  Recordá atender la cola dentro de los 30 segundos.")
            conclusiones.append("💡  Si los servidores están llenos, liberá espacio primero.")
            conclusiones.append("📖  Least Connections es el mejor algoritmo para este escenario.")
            return conclusiones

        if tasa >= meta_pct:
            conclusiones.append(f"✅  Superaste la meta del {meta_pct}%: tu infraestructura aguantó la carga real.")
        else:
            conclusiones.append(f"❌  No alcanzaste el {meta_pct}%: la infraestructura fue insuficiente.")

        if caidos > 0:
            conclusiones.append("⚠️  Quedaron servidores caídos: la redundancia no fue suficiente.")
        else:
            conclusiones.append("✅  Todos los servidores sobrevivieron: buena gestión de fallos.")

        if rechazados == 0:
            conclusiones.append("✅  Ningún estudiante fue rechazado: infraestructura bien dimensionada.")
        elif rechazados < 1000:
            conclusiones.append("⚠️  Pocos rechazos: considerá aumentar la capacidad por servidor.")
        else:
            conclusiones.append(f"❌  {rechazados:,} rechazados: necesitás más servidores o mayor capacidad.")

        conclusiones.append("📖  Least Connections es el algoritmo más adecuado para sesiones de matrícula.")
        conclusiones.append("📖  Escalar horizontalmente (más servidores) es más efectivo que escalar verticalmente.")

        return conclusiones