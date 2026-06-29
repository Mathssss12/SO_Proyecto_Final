# ============================================================
#  sistema_de_matricula.py
#  Orquestador central con motor de Victoria/Derrota y Misiones
# ============================================================

import random
from typing import List, Optional
from estados import AlgoritmoBalanceo, EstadoServidor, TipoFallo
from estudiante import Estudiante
from servidor_web import ServidorWeb
from balanceador_de_carga import BalanceadorDeCarga
from gestor_de_sesiones import GestorDeSesiones


class GestorDeMisiones:
    def __init__(self, activo: bool = False):
        self.activo = activo
        self.mision_actual = 1 if activo else 0
        self.textos = {
            1: (
                "📌 PASO 1 de 3  —  SON LAS 8:00 AM\n"
                "Miles de estudiantes quieren matricularse ahora mismo.\n"
                "Presiona 'Enviar ola de estudiantes' para abrir el portal."
            ),
            2: (
                "📌 PASO 2 de 3  —  LIBERA ESPACIO Y ATIENDE LA COLA\n"
                "Los servidores están ocupados y hay estudiantes esperando.\n"
                "Primero presiona 'Liberar espacio en servidores',\n"
                "luego presiona 'Atender cola de espera'."
            ),
            3: (
                "📌 PASO 3 de 3  —  ¡SIGUE MATRICULANDO!\n"
                "Excelente. Ahora repite el ciclo:\n"
                "Envía más olas → Libera espacio → Atiende la cola.\n"
                "Cuando quieras, presiona 'Ver Resultados Finales'."
            ),
            5: (
                "✅  ¡TUTORIAL COMPLETADO!\n"
                "Aprendiste cómo funciona una infraestructura de servidores.\n"
                "Presiona 'Ver Resultados Finales' para ver tu puntuación."
            ),
        }
        self.completados = set()
        # Flag para saber si el paso 2 fue completado (liberar + cola)
        self._libero_espacio = False
        self._atendio_cola   = False

    def instruccion(self) -> str:
        if not self.activo:
            return ""
        return self.textos.get(self.mision_actual, "")

    def avanzar(self, paso: int):
        if self.activo:
            if self.mision_actual == paso:
                self.mision_actual += 1
        else:
            self.completados.add(paso)

    def completado(self) -> bool:
        return self.mision_actual >= 3

    def habilitado(self, paso: int) -> bool:
        if not self.activo:
            return True
        # Mapeo de botones a pasos:
        # 1 = enviar ola
        # 2 = liberar espacio (siempre disponible desde paso 2)
        # 3 = atender cola (disponible desde paso 2)
        # 4 = fallo (siempre disponible, opcional)
        # 5 = reparar (siempre disponible)
        # 99 = ver resultados (solo al completar)
        if paso == 4:   # fallo: siempre disponible
            return True
        if paso == 5:   # reparar: siempre disponible
            return True
        if paso == 99:  # resultados: solo al completar
            return self.completado()
        if paso == 1:   # enviar ola: paso 1 o cuando ya completó
            return self.mision_actual == 1 or self.completado()
        if paso == 2:   # liberar: disponible desde paso 2
            return self.mision_actual >= 2
        if paso == 3:   # cola: disponible desde paso 2
            return self.mision_actual >= 2
        return False

    def forzar_avance(self):
        if self.activo and not self.completado():
            self.mision_actual += 1

    def registrar_libero_espacio(self):
        self._libero_espacio = True
        self._verificar_paso2()

    def registrar_atendio_cola(self):
        self._atendio_cola = True
        self._verificar_paso2()

    def _verificar_paso2(self):
        """Avanza del paso 2 al 3 cuando se hicieron ambas acciones."""
        if self.mision_actual == 2 and self._libero_espacio and self._atendio_cola:
            self.mision_actual = 3
            self._libero_espacio = False
            self._atendio_cola   = False


class SistemaDeMatricula:
    TOTAL_ESTUDIANTES = 15_000
    META_PORCENTAJE   = 60
    META_MATRICULADOS = int(TOTAL_ESTUDIANTES * META_PORCENTAJE / 100)  # 9.000

    def __init__(
        self,
        num_servidores: int,
        capacidad_por_servidor: int,
        algoritmo: AlgoritmoBalanceo,
        modo_misiones: bool = False
    ):
        self.servidores: List[ServidorWeb] = [
            ServidorWeb(id=i + 1, capacidad_maxima=capacidad_por_servidor)
            for i in range(num_servidores)
        ]
        self.balanceador     = BalanceadorDeCarga(algoritmo)
        self.gestor_sesiones = GestorDeSesiones()
        self.gestor_misiones = GestorDeMisiones(modo_misiones)

        self.cola_espera: List[Estudiante] = []
        self.log_eventos: List[str]        = []
        self.ronda        = 0
        self.estado_juego = "EN_CURSO"
        self.total_enviados = 0

    @property
    def estudiantes_restantes(self) -> int:
        return max(0, self.TOTAL_ESTUDIANTES - self.total_enviados)

    @property
    def porcentaje_matriculados(self) -> float:
        return (self.balanceador.peticiones_redirigidas / self.TOTAL_ESTUDIANTES) * 100

    @property
    def meta_alcanzada(self) -> bool:
        return self.balanceador.peticiones_redirigidas >= self.META_MATRICULADOS

    def registrar_evento(self, mensaje: str):
        self.log_eventos.append(f"  [Ronda {self.ronda}] {mensaje}")

    def procesar_ola_de_estudiantes(self, estudiantes: List[Estudiante]):
        if self.estado_juego != "EN_CURSO":
            return
        self.ronda += 1

        if self.total_enviados + len(estudiantes) > self.TOTAL_ESTUDIANTES:
            cantidad_permitida = self.TOTAL_ESTUDIANTES - self.total_enviados
            estudiantes = estudiantes[:cantidad_permitida]
            self.registrar_evento(
                f"⚠️  Solo quedan {cantidad_permitida:,} estudiantes por enviar."
            )

        if not estudiantes:
            self.registrar_evento("ℹ️  Todos los estudiantes ya fueron enviados al portal.")
            return

        self.total_enviados += len(estudiantes)
        self.registrar_evento(
            f"⚡ Ola de {len(estudiantes):,} estudiantes "
            f"| Total enviados: {self.total_enviados:,}/{self.TOTAL_ESTUDIANTES:,}"
        )

        for estudiante in estudiantes:
            estudiante.intentos += 1
            servidor = self.balanceador.asignar(self.servidores, estudiante)
            if servidor:
                token = self.gestor_sesiones.iniciar_sesion(estudiante)
                self.registrar_evento(
                    f"🟢 {estudiante.nombre} → Servidor #{servidor.id} | Token: {token}"
                )
            else:
                self.cola_espera.append(estudiante)
                self.registrar_evento(
                    f"🟡 {estudiante.nombre} → Sin servidor, va a cola."
                )

        # Paso 1: enviar ola → avanza a paso 2
        self.gestor_misiones.avanzar(1)
        self.evaluar_condiciones()

    def simular_fallo(self, tipo: TipoFallo, servidor_id: Optional[int] = None):
        if self.estado_juego != "EN_CURSO":
            return
        self.ronda += 1

        if servidor_id is not None:
            objetivo = next((s for s in self.servidores if s.id == servidor_id), None)
            if objetivo:
                objetivo.aplicar_fallo()
        else:
            activos = [s for s in self.servidores if s.estado != EstadoServidor.CAIDO]
            if activos:
                random.choice(activos).aplicar_fallo()

        self.registrar_evento(f"🔴 FALLO [{tipo.value}] detectado en el sistema.")
        # No avanza ningún paso del tutorial, es opcional
        self.evaluar_condiciones()

    def recuperar_servidor(self, servidor_id: int):
        servidor = next((s for s in self.servidores if s.id == servidor_id), None)
        if servidor:
            servidor.recuperar()
            self.registrar_evento(f"🔧 Servidor #{servidor_id} recuperado y vuelto a línea.")
        # No avanza ningún paso del tutorial, es parte del flujo opcional de fallo

    def procesar_cola_espera(self, cantidad: int = 10):
        if self.estado_juego != "EN_CURSO":
            return
        self.ronda += 1
        procesados    = 0
        aun_en_espera = []

        for estudiante in self.cola_espera:
            if procesados >= cantidad:
                aun_en_espera.append(estudiante)
                continue
            servidor = self.balanceador.asignar(self.servidores, estudiante)
            if servidor:
                self.gestor_sesiones.iniciar_sesion(estudiante)
                procesados += 1
            else:
                aun_en_espera.append(estudiante)

        self.cola_espera = aun_en_espera
        self.registrar_evento(
            f"📤 Cola procesada: {procesados:,} atendidos, "
            f"{len(self.cola_espera):,} esperando."
        )

        # Registrar en gestor para verificar paso 2
        self.gestor_misiones.registrar_atendio_cola()
        self.evaluar_condiciones()

    def liberar_carga_servidores(self, cantidad_por_servidor: int = 80):
        self.ronda += 1
        liberados_total = 0

        for servidor in self.servidores:
            if servidor.estado == EstadoServidor.CAIDO:
                continue
            liberados = min(cantidad_por_servidor, servidor.peticiones_actuales)
            for _ in range(liberados):
                servidor.procesar_peticion()
            liberados_total += liberados

        if liberados_total > 0:
            self.registrar_evento(
                f"🔄 {liberados_total:,} estudiantes completaron su matrícula "
                f"y liberaron espacio en los servidores."
            )
        else:
            self.registrar_evento(
                "ℹ️  Los servidores ya estaban libres, no había carga que liberar."
            )

        # Registrar en gestor para verificar paso 2
        self.gestor_misiones.registrar_libero_espacio()

    def evaluar_condiciones(self):
        # En tutorial NUNCA hay derrota automática
        if self.gestor_misiones.activo:
            return

        activos = sum(1 for s in self.servidores if s.estado != EstadoServidor.CAIDO)
        if activos == 0:
            self.estado_juego = "DERROTA"