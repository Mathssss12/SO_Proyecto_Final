# ============================================================
#  balanceador_de_carga.py
#
#  - Round Robin: turno rotativo equitativo
#  - Least Connections: al servidor con menos conexiones activas
#  - Weighted Round Robin: turno rotativo ponderado por peso
# ============================================================

from typing import List, Optional
from estados import AlgoritmoBalanceo
from estudiante import Estudiante
from servidor_web import ServidorWeb

#clase BalanceadorDeCarga que implementa los algoritmos de balanceo de carga para distribuir peticiones entre servidores web.
class BalanceadorDeCarga:
    # Inicializa el balanceador con un algoritmo específico y variables de seguimiento.
    def __init__(self, algoritmo: AlgoritmoBalanceo):
        self.algoritmo = algoritmo
        self.peticiones_redirigidas = 0
        self.peticiones_rechazadas  = 0

        # Round Robin
        self._rr_indice = 0

        # Weighted Round Robin
        self._wrr_indice  = 0
        self._wrr_conteo  = 0  # cuántas veces se ha usado el servidor actual en este ciclo

        # Asignar una petición a un servidor disponible según el algoritmo seleccionado.
    def asignar(self, servidores: List[ServidorWeb], estudiante: Estudiante) -> Optional[ServidorWeb]:
        disponibles = [s for s in servidores if s.tiene_espacio()]

        if not disponibles:
            self.peticiones_rechazadas += 1
            return None

        if self.algoritmo == AlgoritmoBalanceo.ROUND_ROBIN:
            servidor = self._round_robin(disponibles)
        elif self.algoritmo == AlgoritmoBalanceo.LEAST_CONNECTIONS:
            servidor = self._least_connections(disponibles)
        elif self.algoritmo == AlgoritmoBalanceo.WEIGHTED_ROUND_ROBIN:
            servidor = self._weighted_round_robin(disponibles)
        else:
            servidor = disponibles[0]

        if servidor and servidor.recibir_peticion():
            self.peticiones_redirigidas += 1
            return servidor

        self.peticiones_rechazadas += 1
        return None

    # ── Round Robin ───────────────────────────────────────────
    # Distribuye peticiones en orden rotativo entre servidores.
    # Cada servidor recibe exactamente la misma cantidad de peticiones.
    # Ideal cuando todos los servidores tienen la misma capacidad.

    def _round_robin(self, disponibles: List[ServidorWeb]) -> ServidorWeb:
        self._rr_indice = self._rr_indice % len(disponibles)
        servidor = disponibles[self._rr_indice]
        self._rr_indice += 1
        return servidor

    # ── Least Connections ─────────────────────────────────────
    # Envía cada nueva petición al servidor con MENOS conexiones
    # activas en ese momento.
    # Ideal para sesiones largas (como matrículas) donde cada
    # usuario tarda diferente tiempo, evitando acumular carga
    # en un solo nodo mientras otro está casi vacío.

    def _least_connections(self, disponibles: List[ServidorWeb]) -> ServidorWeb:
        return min(disponibles, key=lambda s: s.peticiones_actuales)

    # ── Weighted Round Robin ──────────────────────────────────
    # Igual que Round Robin pero con pesos: un servidor con peso 3
    # recibe 3 peticiones por cada 1 que recibe un servidor de peso 1.
    # Ideal cuando los servidores tienen distinta capacidad de hardware.
    # En el juego: el servidor #1 tiene peso 1, el #2 tiene peso 2, etc.

    def _weighted_round_robin(self, disponibles: List[ServidorWeb]) -> ServidorWeb:
        # Ordenar por id para consistencia
        disponibles_ord = sorted(disponibles, key=lambda s: s.id)

        # Asignar pesos automáticos si todos valen 1 (primer uso)
        for i, srv in enumerate(disponibles_ord):
            if srv.peso == 1:
                srv.peso = i + 1  # servidor #1 → peso 1, #2 → peso 2, etc.

        # Expandir la lista respetando los pesos
        # Ejemplo: peso=[2,3] → [srv1, srv1, srv2, srv2, srv2]
        lista_ponderada = []
        for srv in disponibles_ord:
            lista_ponderada.extend([srv] * srv.peso)

        if not lista_ponderada:
            return disponibles_ord[0]

        self._wrr_indice = self._wrr_indice % len(lista_ponderada)
        servidor = lista_ponderada[self._wrr_indice]
        self._wrr_indice += 1
        return servidor