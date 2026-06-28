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


class PantallaResultados(tk.Frame):
    def __init__(self, parent, sistema: SistemaDeMatricula, al_salir):
        super().__init__(parent, bg=COLOR_FONDO)
        self.sistema  = sistema
        self.al_salir = al_salir
        self._construir()

    def _construir(self):
        redir  = self.sistema.balanceador.peticiones_redirigidas
        rechaz = self.sistema.balanceador.peticiones_rechazadas
        total  = redir + rechaz
        tasa   = (redir / total * 100) if total > 0 else 0
        caidos = sum(1 for s in self.sistema.servidores if s.estado == EstadoServidor.CAIDO)

        # ── Determinar calificación ───────────────────────────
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
            if caidos == 0 and tasa >= 90:
                emoji        = "🏆"
                calificacion = "🏆  INFRAESTRUCTURA PERFECTA"
                color_cal    = COLOR_VERDE
                mensaje_cal  = "Alta disponibilidad total.\n¡Ningún estudiante se quedó sin atención!"
            elif tasa >= 75:
                emoji        = "🥇"
                calificacion = "🥇  MUY BUENA"
                color_cal    = COLOR_VERDE
                mensaje_cal  = "Tu sistema resistió bien la carga.\nPocos estudiantes quedaron sin atención."
            elif tasa >= 55:
                emoji        = "🥈"
                calificacion = "🥈  ACEPTABLE"
                color_cal    = COLOR_AMARILLO
                mensaje_cal  = "El sistema funcionó pero con pérdidas.\nMuchos estudiantes no pudieron matricularse."
            elif tasa >= 35:
                emoji        = "🥉"
                calificacion = "🥉  DEFICIENTE"
                color_cal    = COLOR_AMARILLO
                mensaje_cal  = "Más de la mitad de los estudiantes fueron rechazados.\nNecesitas más servidores o mayor capacidad."
            else:
                emoji        = "💀"
                calificacion = "💀  COLAPSO TOTAL"
                color_cal    = COLOR_ROJO
                mensaje_cal  = "El sistema falló completamente.\nIgual que el escenario original sin infraestructura."

        # ── Cabecera ──────────────────────────────────────────
        tk.Frame(self, bg=color_cal, height=4).pack(fill="x")

        tk.Label(
            self, text=emoji,
            font=("Courier New", 52),
            bg=COLOR_FONDO, fg=color_cal
        ).pack(pady=(20, 0))

        tk.Label(
            self, text="RESULTADO FINAL",
            font=("Courier New", 11),
            bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE
        ).pack()

        tk.Label(
            self, text=calificacion,
            font=("Courier New", 20, "bold"),
            bg=COLOR_FONDO, fg=color_cal
        ).pack(pady=(4, 6))

        tk.Label(
            self, text=mensaje_cal,
            font=FUENTE_NORMAL,
            bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE,
            justify="center"
        ).pack(pady=(0, 16))

        # ── Estadísticas ──────────────────────────────────────
        stats = tk.Frame(self, bg=COLOR_PANEL)
        stats.pack(padx=60, pady=(0, 10), fill="x")
        tk.Frame(stats, bg=color_cal, height=2).pack(fill="x")

        tk.Label(
            stats, text="RESUMEN DE TU SIMULACIÓN",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_ACENTO, pady=10
        ).pack()

        datos = [
            ("Servidores desplegados",     str(len(self.sistema.servidores)),        COLOR_TEXTO),
            ("Servidores caídos al final", str(caidos),                              COLOR_ROJO if caidos > 0 else COLOR_VERDE),
            ("Algoritmo utilizado",        self.sistema.balanceador.algoritmo.value, COLOR_ACENTO),
            ("Total de peticiones",        str(total),                               COLOR_TEXTO),
            ("Estudiantes atendidos",      f"{redir}  ({tasa:.1f}%)",               COLOR_VERDE if tasa >= 75 else (COLOR_AMARILLO if tasa >= 40 else COLOR_ROJO)),
            ("Estudiantes rechazados",     str(rechaz),                              COLOR_ROJO if rechaz > 0 else COLOR_VERDE),
            ("Aún en cola de espera",      str(len(self.sistema.cola_espera)),       COLOR_AMARILLO if self.sistema.cola_espera else COLOR_VERDE),
        ]

        for etiqueta, valor, color in datos:
            fila = tk.Frame(stats, bg=COLOR_PANEL)
            fila.pack(fill="x", padx=20, pady=2)
            tk.Label(
                fila, text=etiqueta + ":",
                font=FUENTE_NORMAL, bg=COLOR_PANEL,
                fg=COLOR_TEXTO_SUAVE, width=28, anchor="w"
            ).pack(side="left")
            tk.Label(
                fila, text=valor,
                font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=color
            ).pack(side="left")

        # ── Retroalimentación ─────────────────────────────────
        tk.Frame(stats, bg=COLOR_BORDE, height=1).pack(fill="x", pady=(10, 0))

        tk.Label(
            stats, text="💡  LO QUE APRENDISTE HOY",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_AMARILLO, pady=8
        ).pack()

        for c in self._generar_conclusiones(tasa, caidos, rechaz):
            tk.Label(
                stats, text=c,
                font=FUENTE_PEQUEÑA,
                bg=COLOR_PANEL, fg=COLOR_TEXTO,
                anchor="w", justify="left"
            ).pack(fill="x", padx=20, pady=2)

        tk.Frame(stats, bg=color_cal, height=2).pack(fill="x", pady=(10, 0))

        # ── Botón salir ───────────────────────────────────────
        BotonJuego(
            self, "SALIR DEL JUEGO",
            self.al_salir, color_acento=COLOR_TEXTO_SUAVE
        ).pack(pady=20)

    def _generar_conclusiones(self, tasa: float, caidos: int, rechazados: int) -> list:
        conclusiones = []

        if caidos > 0:
            conclusiones.append("⚠️  Quedaron servidores caídos: la redundancia no fue suficiente.")
        else:
            conclusiones.append("✅  Todos los servidores sobrevivieron: buena gestión de fallos.")

        if tasa >= 90:
            conclusiones.append("✅  Tasa de éxito excelente: el balanceador distribuyó bien la carga.")
        elif tasa >= 60:
            conclusiones.append("⚠️  Tasa media: algunos estudiantes no pudieron conectarse.")
        else:
            conclusiones.append("❌  Tasa baja: el sistema no tenía suficiente capacidad para la demanda.")

        if rechazados == 0:
            conclusiones.append("✅  Ningún estudiante fue rechazado: infraestructura bien dimensionada.")
        elif rechazados < 50:
            conclusiones.append("⚠️  Pocos rechazos: considera aumentar la capacidad por servidor.")
        else:
            conclusiones.append("❌  Muchos rechazos: necesitas más servidores o mayor capacidad.")

        conclusiones.append("📖  Clave: balanceo de carga + redundancia = alta disponibilidad real.")

        return conclusiones