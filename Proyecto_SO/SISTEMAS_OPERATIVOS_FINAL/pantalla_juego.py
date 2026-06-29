# ============================================================
#  pantalla_juego.py
#  Pantalla principal del juego
# ============================================================

import tkinter as tk
import random
from estilos import (
    COLOR_FONDO, COLOR_PANEL, COLOR_ACENTO, COLOR_AMARILLO,
    COLOR_ROJO, COLOR_VERDE, COLOR_BORDE, COLOR_TEXTO,
    COLOR_TEXTO_SUAVE, COLOR_BOTON,
    FUENTE_TITULO, FUENTE_SUBTIT, FUENTE_NORMAL, FUENTE_PEQUEÑA,
    NOMBRES
)
from componentes import BotonJuego, PanelModalInterno
from estados import EstadoServidor, TipoFallo
from estudiante import Estudiante
from sistema_de_matricula import SistemaDeMatricula

OLA_TUTORIAL    = 1_000
SEGUNDOS_LIMITE = 30

# Clase PantallaJuego que representa la pantalla principal del juego,
class PantallaJuego(tk.Frame):

    # Inicializa la pantalla del juego con el contenedor padre, el sistema de matrícula y la función de callback al finalizar.
    def __init__(self, parent, sistema: SistemaDeMatricula, al_finalizar):
        super().__init__(parent, bg=COLOR_FONDO)
        self.sistema      = sistema
        self.al_finalizar = al_finalizar
        self.contador_id  = 1
        self.modal_activo = None

        self._segundos_restantes = SEGUNDOS_LIMITE
        self._job_contador       = None
        self._contador_activo    = False

        self._construir()
        self._actualizar_vista()

    # ── Construcción ──────────────────────────────────────────

    # Construye la interfaz de la pantalla del juego, incluyendo cabecera,
    #  paneles de servidores, métricas, acciones y registro de eventos.
    def _construir(self):
        cabecera = tk.Frame(self, bg=COLOR_PANEL)
        cabecera.pack(fill="x")
        tk.Frame(cabecera, bg=COLOR_ACENTO, height=3).pack(fill="x")

        cont_cab = tk.Frame(cabecera, bg=COLOR_PANEL)
        cont_cab.pack(fill="x", padx=20)

        tk.Label(
            cont_cab,
            text="🎓  PORTAL DE MATRÍCULAS — SALA DE CONTROL",
            font=FUENTE_TITULO, bg=COLOR_PANEL, fg=COLOR_ACENTO, pady=10
        ).pack(side="left", expand=True, anchor="center", padx=(50, 0))

        tk.Button(
            cont_cab, text="?",
            font=("Courier New", 12, "bold"),
            bg=COLOR_BOTON, fg=COLOR_AMARILLO,
            activebackground=COLOR_BOTON, activeforeground=COLOR_AMARILLO,
            relief="flat", bd=0, width=3, height=1,
            cursor="hand2", command=self._mostrar_ayuda
        ).pack(side="right", padx=10, pady=10)

        if self.sistema.gestor_misiones.activo:
            self.lbl_mision = tk.Label(
                self, text="",
                font=FUENTE_PEQUEÑA,
                bg=COLOR_VERDE, fg=COLOR_FONDO,
                pady=8, padx=15, justify="center", wraplength=900
            )
            self.lbl_mision.pack(fill="x")
        else:
            self.lbl_sugerencia = tk.Label(
                self,
                text="👆 Comienza enviando una ola de estudiantes.",
                font=FUENTE_PEQUEÑA,
                bg=COLOR_BORDE, fg=COLOR_TEXTO, pady=5
            )
            self.lbl_sugerencia.pack(fill="x")
            self._construir_panel_contexto()
            self._construir_barra_progreso()

        cuerpo = tk.Frame(self, bg=COLOR_FONDO)
        cuerpo.pack(fill="both", expand=True, padx=10, pady=10)

        izq = tk.Frame(cuerpo, bg=COLOR_FONDO)
        izq.pack(side="left", fill="both", expand=True, padx=(0, 5))
        self._panel_servidores(izq)
        self._panel_metricas(izq)

        der = tk.Frame(cuerpo, bg=COLOR_FONDO)
        der.pack(side="left", fill="both", expand=True, padx=(5, 0))
        self._panel_acciones(der)
        self._panel_log(der)

    # Construye el panel de contexto, mostrando información sobre el estado actual
    #  del juego y un contador de tiempo para atender la cola.
    def _construir_panel_contexto(self):
        frame = tk.Frame(self, bg=COLOR_BOTON)
        frame.pack(fill="x", padx=10, pady=(4, 0))

        tk.Label(
            frame, text="📊  ¿QUÉ ESTÁ PASANDO AHORA?",
            font=FUENTE_PEQUEÑA, bg=COLOR_BOTON, fg=COLOR_ACENTO, pady=4
        ).pack(side="left", padx=10)

        self.lbl_contexto = tk.Label(
            frame,
            text="El sistema está listo. Envía estudiantes para comenzar.",
            font=FUENTE_PEQUEÑA, bg=COLOR_BOTON, fg=COLOR_TEXTO,
            pady=4, justify="left"
        )
        self.lbl_contexto.pack(side="left", padx=10)

        self.frame_contador = tk.Frame(frame, bg=COLOR_BOTON)
        self.frame_contador.pack(side="right", padx=10)

        self.lbl_contador_desc = tk.Label(
            self.frame_contador, text="",
            font=FUENTE_PEQUEÑA, bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE
        )
        self.lbl_contador_desc.pack(side="right", padx=(0, 6))

        self.lbl_contador = tk.Label(
            self.frame_contador, text="",
            font=("Courier New", 14, "bold"),
            bg=COLOR_BOTON, fg=COLOR_ROJO
        )
        self.lbl_contador.pack(side="right")

    # Construye la barra de progreso, mostrando el porcentaje de estudiantes matriculados 
    # y la meta a alcanzar.
    def _construir_barra_progreso(self):
        frame = tk.Frame(self, bg=COLOR_PANEL)
        frame.pack(fill="x")
        tk.Frame(frame, bg=COLOR_BORDE, height=1).pack(fill="x")

        contenido = tk.Frame(frame, bg=COLOR_PANEL)
        contenido.pack(fill="x", padx=15, pady=6)

        tk.Label(
            contenido,
            text=f"META: matricular el {self.sistema.META_PORCENTAJE}% "
                 f"({self.sistema.META_MATRICULADOS:,} de {self.sistema.TOTAL_ESTUDIANTES:,} estudiantes)",
            font=FUENTE_PEQUEÑA, bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE
        ).pack(side="left")

        self.lbl_progreso_num = tk.Label(
            contenido,
            text=f"0 / {self.sistema.TOTAL_ESTUDIANTES:,}",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_ACENTO
        )
        self.lbl_progreso_num.pack(side="right")

        barra_cont = tk.Frame(frame, bg=COLOR_PANEL)
        barra_cont.pack(fill="x", padx=15, pady=(0, 6))

        self.barra_fondo = tk.Frame(barra_cont, bg=COLOR_BORDE, height=16)
        self.barra_fondo.pack(fill="x")
        self.barra_fondo.pack_propagate(False)

        self.barra_relleno = tk.Frame(self.barra_fondo, bg=COLOR_ACENTO, height=16, width=0)
        self.barra_relleno.place(x=0, y=0)

        tk.Frame(frame, bg=COLOR_BORDE, height=1).pack(fill="x")

    # ── Temporizador ──────────────────────────────────────────

    # Inicia el contador de tiempo para atender la cola de espera, si no está activo.
    def _iniciar_contador(self):
        if self._contador_activo:
            return
        self._segundos_restantes = SEGUNDOS_LIMITE
        self._contador_activo    = True
        self._tick_contador()

    # Pausa el contador de tiempo, deteniendo la actualización y 
    # reiniciando los segundos restantes.
    def _pausar_contador(self):
        self._contador_activo = False
        if self._job_contador:
            self.after_cancel(self._job_contador)
            self._job_contador = None
        self._segundos_restantes = SEGUNDOS_LIMITE
        if hasattr(self, "lbl_contador"):
            self.lbl_contador.configure(text="")
            self.lbl_contador_desc.configure(text="")

    # Actualiza el contador de tiempo, decrementando los segundos restantes y
    def _tick_contador(self):
        if not self._contador_activo:
            return
        s     = self._segundos_restantes
        color = COLOR_VERDE if s > 20 else (COLOR_AMARILLO if s > 10 else COLOR_ROJO)
        if hasattr(self, "lbl_contador"):
            self.lbl_contador.configure(text=f"⏱ {s}s", fg=color)
            self.lbl_contador_desc.configure(text="para atender la cola →")
        if self._segundos_restantes <= 0:
            self._derrota_por_tiempo()
            return
        self._segundos_restantes -= 1
        self._job_contador = self.after(1000, self._tick_contador)

    # Maneja la derrota por tiempo, pausando el contador,
    #  cambiando el estado del juego a DERROTA,
    def _derrota_por_tiempo(self):
        self._pausar_contador()
        self.sistema.estado_juego = "DERROTA"
        self.sistema.registrar_evento(
            "💀 DERROTA: La cola no fue atendida a tiempo. "
            "Los estudiantes abandonaron el portal."
        )
        self._actualizar_vista()
        self.after(1200, self.al_finalizar)

    # ── Paneles ───────────────────────────────────────────────

    # Construye el panel de servidores, mostrando el estado de cada servidor
    def _panel_servidores(self, parent):
        frame = tk.Frame(parent, bg=COLOR_PANEL)
        frame.pack(fill="x", pady=(0, 8))
        tk.Frame(frame, bg=COLOR_ACENTO, height=2).pack(fill="x")
        tk.Label(
            frame, text="ESTADO DE TUS SERVIDORES",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_ACENTO, pady=8
        ).pack()
        self.frame_servidores_interno = tk.Frame(frame, bg=COLOR_PANEL)
        self.frame_servidores_interno.pack(fill="x", padx=10, pady=(0, 10))

    # Construye el panel de métricas, mostrando información en tiempo real sobre
    def _panel_metricas(self, parent):
        frame = tk.Frame(parent, bg=COLOR_PANEL)
        frame.pack(fill="x", pady=(0, 8))
        tk.Frame(frame, bg=COLOR_VERDE, height=2).pack(fill="x")
        tk.Label(
            frame, text="MÉTRICAS EN TIEMPO REAL",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_VERDE, pady=8
        ).pack()

        grid = tk.Frame(frame, bg=COLOR_PANEL)
        grid.pack(fill="x", padx=10, pady=(0, 10))

        self.lbl_matriculados = self._metrica(grid, "Matriculados", "0",   COLOR_VERDE,       0)
        self.lbl_cola         = self._metrica(grid, "En cola",      "0",   COLOR_AMARILLO,    1)
        self.lbl_rechazadas   = self._metrica(grid, "Rechazados",   "0",   COLOR_ROJO,        2)
        self.lbl_restantes    = self._metrica(grid, "Por enviar",   f"{self.sistema.TOTAL_ESTUDIANTES:,}", COLOR_ACENTO, 3)
        self.lbl_tasa         = self._metrica(grid, "% Meta",       "0%",  COLOR_TEXTO_SUAVE, 4)

    # Construye el panel de contexto, mostrando información sobre el estado actual
    def _metrica(self, parent, etiqueta, valor, color, col):
        f = tk.Frame(parent, bg=COLOR_BOTON)
        f.grid(row=0, column=col, padx=4, pady=4, sticky="nsew")
        parent.grid_columnconfigure(col, weight=1)
        lbl = tk.Label(f, text=valor, font=("Courier New", 18, "bold"), bg=COLOR_BOTON, fg=color)
        lbl.pack(pady=(8, 0))
        tk.Label(f, text=etiqueta, font=FUENTE_PEQUEÑA, bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE).pack(pady=(0, 8))
        return lbl

    # Construye el panel de acciones, mostrando botones para enviar olas de estudiantes,
    def _panel_acciones(self, parent):
        frame = tk.Frame(parent, bg=COLOR_PANEL)
        frame.pack(fill="x", pady=(0, 8))
        tk.Frame(frame, bg=COLOR_AMARILLO, height=2).pack(fill="x")
        tk.Label(
            frame, text="ACCIONES DISPONIBLES",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_AMARILLO, pady=8
        ).pack()

        self.btn_ola     = self._boton_accion(frame, "Enviar ola de estudiantes",    "Abre el portal para que lleguen estudiantes.",    self._accion_estudiantes, COLOR_ACENTO)
        self.btn_fallo   = self._boton_accion(frame, "Provocar un fallo  (opcional)", "Simula que un servidor deja de funcionar.",      self._accion_fallo,       COLOR_ROJO)
        self.btn_rep     = self._boton_accion(frame, "Reparar servidor caído",        "Vuelve a encender un servidor que se apagó.",    self._accion_reparar,     COLOR_VERDE)
        self.btn_liberar = self._boton_accion(frame, "Liberar espacio en servidores", "Los estudiantes que terminaron dejan su lugar.", self._accion_liberar,     COLOR_VERDE)
        self.btn_cola    = self._boton_accion(frame, "Atender cola de espera",        "Atiende a los estudiantes que están esperando.", self._accion_cola,        COLOR_AMARILLO)
        self.btn_fin     = self._boton_accion(frame, "Ver Resultados Finales",        "Termina y ve tu calificación.",                  self.al_finalizar,        COLOR_TEXTO_SUAVE)

    # Construye el panel de log, mostrando un registro de eventos del juego en tiempo real.
    def _boton_accion(self, parent, texto, tooltip, comando, color):
        f = tk.Frame(parent, bg=COLOR_BOTON)
        f.pack(fill="x", padx=10, pady=3)
        btn = BotonJuego(f, texto=texto, comando=comando, color_acento=color)
        btn.pack(side="left", padx=(0, 8))
        tk.Label(
            f, text=tooltip, font=FUENTE_PEQUEÑA,
            bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE, justify="left"
        ).pack(side="left", pady=6)
        return btn

    # Construye el panel de log, mostrando un registro de eventos del juego en tiempo real.
    def _panel_log(self, parent):
        frame = tk.Frame(parent, bg=COLOR_PANEL)
        frame.pack(fill="both", expand=True)
        tk.Frame(frame, bg=COLOR_TEXTO_SUAVE, height=2).pack(fill="x")
        tk.Label(
            frame, text="REGISTRO DE EVENTOS",
            font=FUENTE_SUBTIT, bg=COLOR_PANEL, fg=COLOR_TEXTO_SUAVE, pady=8
        ).pack()
        self.log_text = tk.Text(
            frame, bg=COLOR_FONDO, fg=COLOR_TEXTO,
            font=FUENTE_PEQUEÑA, relief="flat", bd=0,
            state="disabled", wrap="word", height=10
        )
        self.log_text.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    # ── Ayuda ─────────────────────────────────────────────────

    # Muestra un modal de ayuda con una guía rápida del juego, explicando las acciones disponibles y las reglas.
    def _mostrar_ayuda(self):
        self._destruir_modal()
        modal = PanelModalInterno(self, "❓  GUÍA RÁPIDA", COLOR_AMARILLO, width=660, height=620)
        self.modal_activo = modal

        tk.Button(
            modal.cabecera, text="×",
            font=("Courier New", 16, "bold"),
            bg=COLOR_PANEL, fg=COLOR_ROJO,
            bd=0, cursor="hand2", command=self._destruir_modal
        ).pack(side="right", padx=15, pady=5)

        guia = (
            "¿QUÉ ES ESTE JUEGO?\n"
            "Simulás ser el administrador del sistema de matrículas\n"
            "de una universidad con 15.000 estudiantes.\n"
            "Tu meta: que al menos el 60% (9.000) pueda matricularse.\n\n"
            "─────────────────────────────────────────\n\n"
            "ENVIAR OLA DE ESTUDIANTES\n"
            "→ Simula que llegan estudiantes al portal.\n"
            "→ Hacé esto varias veces para cubrir los 15.000.\n\n"
            "LIBERAR ESPACIO EN SERVIDORES\n"
            "→ Los estudiantes que terminaron su matrícula se van.\n"
            "→ Usá esto cuando los servidores estén ocupados.\n\n"
            "ATENDER COLA DE ESPERA\n"
            "→ Cuando los servidores tienen espacio libre,\n"
            "  los estudiantes de la cola pueden entrar.\n"
            "→ Usá 'Liberar espacio' primero si están saturados.\n\n"
            "PROVOCAR UN FALLO  (opcional)\n"
            "→ Simula que un servidor se cae.\n"
            "→ Si tenés varios servidores, los otros siguen.\n"
            "→ Podés repararlo con 'Reparar servidor caído'.\n\n"
            "─────────────────────────────────────────\n\n"
            "⚠️  MODO LIBRE: Si hay cola sin atender más de\n"
            "30 segundos, perderás automáticamente.\n\n"
            "El ciclo ganador es:\n"
            "Enviar ola → Liberar espacio → Atender cola → repetir."
        )
        area = tk.Text(
            modal.cuerpo, bg=COLOR_PANEL, fg=COLOR_TEXTO,
            font=FUENTE_NORMAL, relief="flat", wrap="word"
        )
        area.pack(fill="both", expand=True, padx=5, pady=5)
        area.insert("1.0", guia)
        area.configure(state="disabled")

    # ── Modales de acción ─────────────────────────────────────

    # Cierra el modal activo si existe, destruyéndolo y liberando recursos.
    def _destruir_modal(self):
        if self.modal_activo:
            self.modal_activo.destroy()
            self.modal_activo = None

    # Acción de enviar estudiantes, mostrando un modal para seleccionar la cantidad a enviar y procesando la ola de estudiantes.
    def _accion_estudiantes(self):
        self._destruir_modal()

        if self.sistema.gestor_misiones.activo:
            restantes = self.sistema.estudiantes_restantes
            cantidad  = min(OLA_TUTORIAL, restantes)
            if cantidad == 0:
                return
            estudiantes = [
                Estudiante(id=self.contador_id + i, nombre=random.choice(NOMBRES))
                for i in range(cantidad)
            ]
            self.contador_id += cantidad
            self.sistema.procesar_ola_de_estudiantes(estudiantes)
            self._actualizar_vista()
            return

        restantes = self.sistema.estudiantes_restantes
        if restantes == 0:
            modal = PanelModalInterno(self, "TODOS ENVIADOS", COLOR_VERDE, width=460, height=280)
            self.modal_activo = modal
            tk.Label(
                modal.cuerpo,
                text=f"Ya enviaste los {self.sistema.TOTAL_ESTUDIANTES:,} estudiantes.\n"
                     f"Libera espacio y atiende la cola para terminar.",
                font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center"
            ).pack(pady=20)
            BotonJuego(modal, "ENTENDIDO", self._destruir_modal, color_acento=COLOR_VERDE).pack(pady=10)
            return

        modal = PanelModalInterno(self, "ENVIAR OLA DE ESTUDIANTES", COLOR_ACENTO, width=520, height=420)
        self.modal_activo = modal

        tk.Label(
            modal.cuerpo,
            text=f"Quedan {restantes:,} estudiantes sin conectarse\n"
                 f"de un total de {self.sistema.TOTAL_ESTUDIANTES:,}.",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, pady=6
        ).pack()

        tk.Label(
            modal.cuerpo, text="¿Cuántos enviás ahora?",
            font=FUENTE_SUBTIT, bg=COLOR_FONDO, fg=COLOR_ACENTO
        ).pack()

        var_cantidad = tk.IntVar(value=min(1000, restantes))
        lbl_val = tk.Label(
            modal.cuerpo, text=f"{min(1000, restantes):,} estudiantes",
            font=("Courier New", 18, "bold"), bg=COLOR_FONDO, fg=COLOR_ACENTO
        )
        lbl_val.pack()

        tk.Scale(
            modal.cuerpo, from_=1, to=min(3000, restantes),
            orient="horizontal",
            variable=var_cantidad,
            command=lambda v: lbl_val.configure(text=f"{int(float(v)):,} estudiantes"),
            bg=COLOR_FONDO, fg=COLOR_TEXTO, troughcolor=COLOR_BORDE,
            highlightthickness=0, activebackground=COLOR_ACENTO, length=340
        ).pack(pady=10)

        tk.Label(
            modal.cuerpo,
            text="💡  Si la cola crece mucho, liberá espacio primero.\n"
                 "⚠️  Tenés 30 segundos para atender la cola antes de perder.",
            font=FUENTE_PEQUEÑA, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE, justify="center"
        ).pack(pady=4)

        def ejecutar():
            cantidad = var_cantidad.get()
            estudiantes = [
                Estudiante(id=self.contador_id + i, nombre=random.choice(NOMBRES))
                for i in range(cantidad)
            ]
            self.contador_id += cantidad
            self.sistema.procesar_ola_de_estudiantes(estudiantes)
            self._actualizar_vista()
            self._destruir_modal()

        BotonJuego(modal.cuerpo, "✅  ENVIAR", ejecutar, color_acento=COLOR_VERDE).pack(pady=5)
        BotonJuego(modal, "CANCELAR", self._destruir_modal, color_acento=COLOR_ROJO).pack(pady=(0, 10))

    # Acción de provocar un fallo, mostrando un modal para 
    # seleccionar el tipo de fallo y el servidor afectado, y procesando la simulación del fallo.
    def _accion_fallo(self):
        self._destruir_modal()

        if self.sistema.gestor_misiones.activo:
            # Tutorial: fallo automático sin modal, siempre disponible
            self.sistema.simular_fallo(TipoFallo.HARDWARE)
            self._actualizar_vista()
            return

        modal = PanelModalInterno(self, "SIMULAR UN FALLO", COLOR_ROJO, width=540, height=420)
        self.modal_activo = modal

        tk.Label(
            modal.cuerpo,
            text="En la vida real los servidores pueden fallar\n"
                 "por distintas razones. Elige qué tipo querés simular:",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center"
        ).pack(pady=(0, 15))

        var_tipo = tk.StringVar(value="2")
        var_srv  = tk.StringVar(value="0")

        frame_op = tk.Frame(modal.cuerpo, bg=COLOR_FONDO)
        frame_op.pack(fill="both", expand=True, pady=5)

        f_izq = tk.Frame(frame_op, bg=COLOR_FONDO)
        f_izq.pack(side="left", fill="both", expand=True, padx=10)
        tk.Label(f_izq, text="Tipo de fallo:", font=FUENTE_SUBTIT,
                 bg=COLOR_FONDO, fg=COLOR_ROJO).pack(anchor="w", pady=(0, 8))
        for val, txt, desc in [
            ("1", "Sobrecarga",  "Demasiadas peticiones"),
            ("2", "Hardware",    "Servidor apagado físicamente"),
            ("3", "Software",    "Programa del servidor falló"),
            ("4", "DDoS",        "Ataque externo"),
        ]:
            f = tk.Frame(f_izq, bg=COLOR_FONDO)
            f.pack(fill="x", pady=2)
            tk.Radiobutton(
                f, text=txt, variable=var_tipo, value=val,
                font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO,
                selectcolor=COLOR_PANEL, activebackground=COLOR_FONDO,
                activeforeground=COLOR_ACENTO, anchor="w"
            ).pack(side="left")
            tk.Label(f, text=f"— {desc}", font=FUENTE_PEQUEÑA,
                     bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE).pack(side="left", padx=4)

        f_der = tk.Frame(frame_op, bg=COLOR_FONDO)
        f_der.pack(side="right", fill="both", expand=True, padx=10)
        tk.Label(f_der, text="¿En qué servidor?", font=FUENTE_SUBTIT,
                 bg=COLOR_FONDO, fg=COLOR_ROJO).pack(anchor="w", pady=(0, 8))
        tk.Radiobutton(
            f_der, text="Aleatorio",
            variable=var_srv, value="0",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO,
            selectcolor=COLOR_PANEL, activebackground=COLOR_FONDO,
            activeforeground=COLOR_ACENTO, anchor="w"
        ).pack(anchor="w", pady=3)
        for srv in self.sistema.servidores:
            tk.Radiobutton(
                f_der, text=f"Servidor #{srv.id}  ({srv.estado.value})",
                variable=var_srv, value=str(srv.id),
                font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO,
                selectcolor=COLOR_PANEL, activebackground=COLOR_FONDO,
                activeforeground=COLOR_ACENTO, anchor="w"
            ).pack(anchor="w", pady=3)

        def ejecutar():
            t_map = {
                "1": TipoFallo.SOBRECARGA,
                "2": TipoFallo.HARDWARE,
                "3": TipoFallo.SOFTWARE,
                "4": TipoFallo.CIBERATAQUE
            }
            srv_id = None if var_srv.get() == "0" else int(var_srv.get())
            self.sistema.simular_fallo(t_map[var_tipo.get()], srv_id)
            self._actualizar_vista()
            self._destruir_modal()

        BotonJuego(modal.cuerpo, "💥  APLICAR FALLO", ejecutar, color_acento=COLOR_ROJO).pack(pady=5)
        BotonJuego(modal.cuerpo, "CANCELAR", self._destruir_modal, color_acento=COLOR_TEXTO_SUAVE).pack(pady=5)

    # ── Reparar servidor caído ───────────────────────────────
    def _accion_reparar(self):
        self._destruir_modal()
        caidos = [s for s in self.sistema.servidores if s.estado == EstadoServidor.CAIDO]

        if not caidos:
            modal = PanelModalInterno(self, "✅  TODO FUNCIONA BIEN", COLOR_VERDE, width=450, height=260)
            self.modal_activo = modal
            tk.Label(
                modal.cuerpo,
                text="Todos tus servidores están funcionando.\nNo hay nada que reparar ahora mismo.",
                font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center"
            ).pack(pady=10)
            tk.Label(
                modal.cuerpo,
                text="💡 Si querés practicar, provocá un fallo primero.",
                font=FUENTE_PEQUEÑA, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE, justify="center"
            ).pack(pady=6)
            BotonJuego(modal, "ENTENDIDO", self._destruir_modal, color_acento=COLOR_VERDE).pack(pady=10)
            return

        if self.sistema.gestor_misiones.activo:
            self.sistema.recuperar_servidor(caidos[0].id)
            self._actualizar_vista()
            return

        modal = PanelModalInterno(self, "🔧  REPARAR SERVIDOR", COLOR_VERDE, width=480, height=300)
        self.modal_activo = modal
        tk.Label(
            modal.cuerpo,
            text="Estos servidores están caídos.\n¿Cuál querés volver a encender?",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO
        ).pack(pady=10)

        var_srv = tk.StringVar(value=str(caidos[0].id))
        for srv in caidos:
            tk.Radiobutton(
                modal.cuerpo,
                text=f"Servidor #{srv.id}  —  apagado",
                variable=var_srv, value=str(srv.id),
                font=FUENTE_SUBTIT, bg=COLOR_FONDO, fg=COLOR_ROJO,
                selectcolor=COLOR_BORDE
            ).pack(anchor="w", padx=30, pady=4)

        def ejecutar():
            self.sistema.recuperar_servidor(int(var_srv.get()))
            self._actualizar_vista()
            self._destruir_modal()

        BotonJuego(modal.cuerpo, "🔧  ENCENDER SERVIDOR", ejecutar, color_acento=COLOR_VERDE).pack(pady=10)
        BotonJuego(modal, "CANCELAR", self._destruir_modal, color_acento=COLOR_ROJO).pack(pady=(0, 10))

    # ── Liberar espacio en servidores ─────────────────────────
    def _accion_liberar(self):
        self._destruir_modal()

        if self.sistema.gestor_misiones.activo:
            self.sistema.liberar_carga_servidores(cantidad_por_servidor=100)
            self._actualizar_vista()
            return

        hay_carga = any(
            s.peticiones_actuales > 0
            for s in self.sistema.servidores
            if s.estado != EstadoServidor.CAIDO
        )

        if not hay_carga:
            modal = PanelModalInterno(self, "✅  SERVIDORES LIBRES", COLOR_VERDE, width=450, height=260)
            self.modal_activo = modal
            tk.Label(
                modal.cuerpo,
                text="Los servidores ya están libres.\nNo hay carga que liberar ahora mismo.",
                font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center"
            ).pack(pady=10)
            tk.Label(
                modal.cuerpo,
                text="💡 Enviá más estudiantes o atiende la cola.",
                font=FUENTE_PEQUEÑA, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE, justify="center"
            ).pack(pady=6)
            BotonJuego(modal, "ENTENDIDO", self._destruir_modal, color_acento=COLOR_VERDE).pack(pady=10)
            return

        self.sistema.liberar_carga_servidores(cantidad_por_servidor=80)
        if not self.sistema.cola_espera:
            self._pausar_contador()
        self._actualizar_vista()

    # Acción de atender la cola de espera, mostrando un modal para seleccionar la cantidad de estudiantes a atender y procesando la atención de la cola.
    def _accion_cola(self):
        self._destruir_modal()

        if not self.sistema.cola_espera:
            if self.sistema.gestor_misiones.activo and self.sistema.gestor_misiones.mision_actual == 2:
                self.sistema.gestor_misiones.registrar_atendio_cola()
                self._actualizar_vista()
                return

            modal = PanelModalInterno(self, "✅  COLA VACÍA", COLOR_VERDE, width=450, height=270)
            self.modal_activo = modal
            tk.Label(
                modal.cuerpo,
                text="No hay estudiantes esperando.\nTodos los que llegaron fueron atendidos.",
                font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO, justify="center"
            ).pack(pady=10)
            tk.Label(
                modal.cuerpo,
                text="💡 Enviá más estudiantes para continuar.",
                font=FUENTE_PEQUEÑA, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE, justify="center"
            ).pack(pady=6)
            BotonJuego(modal, "VOLVER", self._destruir_modal, color_acento=COLOR_VERDE).pack(pady=10)
            return

        total = len(self.sistema.cola_espera)

        if self.sistema.gestor_misiones.activo:
            self.sistema.procesar_cola_espera(total)
            self._actualizar_vista()
            return

        servidores_con_espacio = any(s.tiene_espacio() for s in self.sistema.servidores)

        modal = PanelModalInterno(self, "⏳  ATENDER COLA DE ESPERA", COLOR_AMARILLO, width=500, height=420)
        self.modal_activo = modal

        tk.Label(
            modal.cuerpo,
            text=f"Hay {total:,} estudiantes esperando.\n¿Cuántos querés atender ahora?",
            font=FUENTE_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO
        ).pack(pady=10)

        if not servidores_con_espacio:
            tk.Label(
                modal.cuerpo,
                text="⚠️  Tus servidores están llenos.\n"
                     "Primero usá 'Liberar espacio' y luego volvé aquí.",
                font=FUENTE_SUBTIT, bg=COLOR_FONDO, fg=COLOR_ROJO, justify="center"
            ).pack(pady=10)
            BotonJuego(modal, "ENTENDIDO", self._destruir_modal, color_acento=COLOR_AMARILLO).pack(pady=10)
            return

        var_cant = tk.IntVar(value=min(500, total))
        lbl_v = tk.Label(
            modal.cuerpo, text=f"{min(500, total):,} estudiantes",
            font=("Courier New", 18, "bold"), bg=COLOR_FONDO, fg=COLOR_AMARILLO
        )
        lbl_v.pack()

        tk.Scale(
            modal.cuerpo, from_=1, to=total, orient="horizontal",
            variable=var_cant,
            command=lambda v: lbl_v.configure(text=f"{int(float(v)):,} estudiantes"),
            bg=COLOR_FONDO, fg=COLOR_TEXTO, troughcolor=COLOR_BORDE,
            highlightthickness=0, activebackground=COLOR_AMARILLO, length=320
        ).pack(pady=10)

        tk.Label(
            modal.cuerpo,
            text="💡 Podés atender de a poco o todos a la vez.",
            font=FUENTE_PEQUEÑA, bg=COLOR_FONDO, fg=COLOR_TEXTO_SUAVE, justify="center"
        ).pack(pady=4)

        def ejecutar():
            self.sistema.procesar_cola_espera(var_cant.get())
            if not self.sistema.cola_espera:
                self._pausar_contador()
            self._actualizar_vista()
            self._destruir_modal()

        BotonJuego(modal.cuerpo, "✅  ATENDER", ejecutar, color_acento=COLOR_AMARILLO).pack(pady=5)
        BotonJuego(modal, "CERRAR", self._destruir_modal, color_acento=COLOR_ROJO).pack(pady=(0, 10))

    # ── Actualizar vista ──────────────────────────────────────

    # Actualiza la vista del juego, mostrando el estado actual de los servidores, métricas y acciones disponibles.
    def _actualizar_vista(self):
        matriculados = self.sistema.balanceador.peticiones_redirigidas
        rechazados   = self.sistema.balanceador.peticiones_rechazadas
        pct_meta     = self.sistema.porcentaje_matriculados
        caidos       = [s for s in self.sistema.servidores if s.estado == EstadoServidor.CAIDO]
        saturados    = [s for s in self.sistema.servidores if s.estado == EstadoServidor.SATURADO]
        restantes    = self.sistema.estudiantes_restantes

        # ── Modo guiado ───────────────────────────────────────
        if self.sistema.gestor_misiones.activo:
            self.lbl_mision.configure(text=self.sistema.gestor_misiones.instruccion())

            # Paso 1: solo enviar ola
            self.btn_ola.configure(
                state="normal" if self.sistema.gestor_misiones.habilitado(1) else "disabled"
            )
            # Fallo y reparar: siempre disponibles (opcionales)
            self.btn_fallo.configure(state="normal")
            self.btn_rep.configure(state="normal")
            # Liberar: desde paso 2
            self.btn_liberar.configure(
                state="normal" if self.sistema.gestor_misiones.habilitado(2) else "disabled"
            )
            # Cola: desde paso 2
            self.btn_cola.configure(
                state="normal" if self.sistema.gestor_misiones.habilitado(3) else "disabled"
            )
            # Resultados: desde paso 3 (completado)
            self.btn_fin.configure(
                state="normal" if self.sistema.gestor_misiones.habilitado(99) else "disabled"
            )

        # ── Modo libre ────────────────────────────────────────
        else:
            if self.sistema.cola_espera and self.sistema.estado_juego == "EN_CURSO":
                self._iniciar_contador()
            elif not self.sistema.cola_espera:
                self._pausar_contador()

            if self.sistema.total_enviados == 0:
                sugerencia = "👆 Comienza enviando una ola de estudiantes."
                contexto   = "El sistema está listo. Enviá estudiantes para comenzar."
            elif caidos:
                sugerencia = "🔴 ¡Hay servidores caídos! Repáralos antes de continuar."
                contexto   = (
                    f"⚠️  {len(caidos)} servidor(es) caído(s). "
                    f"Los otros {len(self.sistema.servidores) - len(caidos)} siguen funcionando."
                )
            elif saturados and self.sistema.cola_espera:
                sugerencia = "🔄 Servidores saturados con cola. ¡Liberá espacio AHORA!"
                contexto   = (
                    f"Servidores llenos + {len(self.sistema.cola_espera):,} en cola. "
                    f"Liberá espacio primero. ⚠️  {self._segundos_restantes}s para actuar."
                )
            elif self.sistema.cola_espera:
                sugerencia = f"⏳ {len(self.sistema.cola_espera):,} esperan. ¡Atendelós ya!"
                contexto   = (
                    f"Hay espacio libre. Atendelós ahora. "
                    f"⚠️  {self._segundos_restantes}s antes de perder."
                )
            elif restantes > 0:
                sugerencia = f"📨 Quedan {restantes:,} estudiantes por enviar."
                contexto   = (
                    f"Todo funciona bien. Atendiste {matriculados:,}. "
                    f"Quedan {restantes:,} por enviar."
                )
            elif pct_meta >= self.sistema.META_PORCENTAJE:
                sugerencia = "🏆 ¡Meta alcanzada! Podés ver los Resultados Finales."
                contexto   = f"¡Lograste el {pct_meta:.1f}%! Podés terminar cuando quieras."
            else:
                sugerencia = f"📉 Vas en {pct_meta:.1f}%. Meta: {self.sistema.META_PORCENTAJE}%."
                contexto   = (
                    f"Atendiste {matriculados:,} de {self.sistema.TOTAL_ESTUDIANTES:,}. "
                    f"Liberá espacio y atiende la cola para mejorar."
                )

            self.lbl_sugerencia.configure(text=sugerencia)
            self.lbl_contexto.configure(text=contexto)
            self._actualizar_barra(matriculados)

        # ── Servidores ────────────────────────────────────────
        for widget in self.frame_servidores_interno.winfo_children():
            widget.destroy()

        for srv in self.sistema.servidores:
            f = tk.Frame(self.frame_servidores_interno, bg=COLOR_BOTON)
            f.pack(fill="x", pady=3)
            color_st = (
                COLOR_VERDE    if srv.estado == EstadoServidor.ACTIVO   else
                COLOR_AMARILLO if srv.estado == EstadoServidor.SATURADO else
                COLOR_ROJO
            )
            tk.Label(
                f, text=f"{srv.estado.value}  Servidor #{srv.id}",
                font=FUENTE_SUBTIT, bg=COLOR_BOTON, fg=color_st
            ).pack(side="left", padx=10, pady=6)

            pct = srv.peticiones_actuales / srv.capacidad_maxima if srv.capacidad_maxima else 0
            barra_f = tk.Frame(f, bg=COLOR_BORDE, height=12, width=150)
            barra_f.pack(side="left", padx=10)
            barra_f.pack_propagate(False)
            relleno_w = int(150 * pct)
            if relleno_w > 0:
                col_b = COLOR_VERDE if pct < 0.6 else (COLOR_AMARILLO if pct < 0.85 else COLOR_ROJO)
                tk.Frame(barra_f, bg=col_b, height=12, width=relleno_w).place(x=0, y=0)

            tk.Label(f, text=f"{srv.peticiones_actuales}/{srv.capacidad_maxima}",
                     font=FUENTE_PEQUEÑA, bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE).pack(side="left", padx=6)
            tk.Label(f, text=f"Procesadas: {srv.peticiones_procesadas:,}",
                     font=FUENTE_PEQUEÑA, bg=COLOR_BOTON, fg=COLOR_TEXTO_SUAVE).pack(side="right", padx=10)

        # ── Métricas ──────────────────────────────────────────
        color_tasa = (
            COLOR_VERDE    if pct_meta >= self.sistema.META_PORCENTAJE else
            COLOR_AMARILLO if pct_meta >= self.sistema.META_PORCENTAJE * 0.6 else
            COLOR_ROJO
        )
        self.lbl_matriculados.configure(text=f"{matriculados:,}")
        self.lbl_cola.configure(text=f"{len(self.sistema.cola_espera):,}")
        self.lbl_rechazadas.configure(text=f"{rechazados:,}")
        self.lbl_restantes.configure(text=f"{restantes:,}")
        self.lbl_tasa.configure(text=f"{pct_meta:.1f}%", fg=color_tasa)

        # ── Log ───────────────────────────────────────────────
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        for ev in self.sistema.log_eventos[-30:]:
            self.log_text.insert("end", ev + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

        # ── Cierre automático solo en derrota modo libre ──────
        if not self.sistema.gestor_misiones.activo and self.sistema.estado_juego == "DERROTA":
            self._pausar_contador()
            self.after(800, self.al_finalizar)

    def _actualizar_barra(self, matriculados: int):
        self.barra_fondo.update_idletasks()
        ancho_total = self.barra_fondo.winfo_width()
        if ancho_total <= 1:
            return
        pct   = min(matriculados / self.sistema.TOTAL_ESTUDIANTES, 1.0)
        ancho = int(ancho_total * pct)
        color_barra = (
            COLOR_VERDE    if pct >= self.sistema.META_PORCENTAJE / 100 else
            COLOR_ACENTO   if pct >= 0.4 else
            COLOR_AMARILLO
        )
        self.barra_relleno.place(x=0, y=0, width=max(0, ancho), height=16)
        self.barra_relleno.configure(bg=color_barra)
        self.lbl_progreso_num.configure(
            text=f"{matriculados:,} / {self.sistema.TOTAL_ESTUDIANTES:,}",
            fg=color_barra
        )