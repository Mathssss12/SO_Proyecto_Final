# ============================================================
#  servidor_web.py
#  Modela un servidor web con capacidad, carga y estado
# ============================================================

from dataclasses import dataclass, field
from estados import EstadoServidor


@dataclass
#Clase ServidorWeb que representa un servidor web en el sistema de matrícula, 
# con atributos de capacidad, carga actual, estado y peso para balanceo de carga.
class ServidorWeb:
    id: int
    capacidad_maxima: int = 100
    peticiones_actuales: int = 0
    estado: EstadoServidor = field(default=EstadoServidor.ACTIVO)
    peticiones_procesadas: int = 0
    peso: int = 1

    # Verifica si el servidor tiene espacio disponible para recibir más peticiones.
    def tiene_espacio(self) -> bool:
        # Acepta ACTIVO y SATURADO, solo rechaza CAIDO
        return (
            self.estado != EstadoServidor.CAIDO and
            self.peticiones_actuales < self.capacidad_maxima
        )

    # Recibe una petición, incrementando la carga actual y actualizando el estado si es necesario.
    def recibir_peticion(self) -> bool:
        if self.tiene_espacio():
            self.peticiones_actuales += 1
            if self.peticiones_actuales >= self.capacidad_maxima * 0.85:
                self.estado = EstadoServidor.SATURADO
            return True
        return False

    # Procesa una petición, decrementando la carga actual y 
    # actualizando el estado si es necesario.
    def procesar_peticion(self) -> bool:
        if self.peticiones_actuales > 0:
            self.peticiones_actuales -= 1
            self.peticiones_procesadas += 1
            if self.peticiones_actuales < self.capacidad_maxima * 0.85:
                self.estado = EstadoServidor.ACTIVO
            return True
        return False

    # Aplica un fallo al servidor, cambiando su estado a CAIDO 
    # y reiniciando la carga actual.
    def aplicar_fallo(self):
        self.estado = EstadoServidor.CAIDO
        self.peticiones_actuales = 0

    # Recupera el servidor de un estado de fallo, cambiando su estado a ACTIVO
    def recuperar(self):
        self.estado = EstadoServidor.ACTIVO
        self.peticiones_actuales = 0

    # Devuelve una representación visual de la carga del servidor en forma de barra de progreso.
    def _barra_carga(self) -> str:
        porcentaje = self.peticiones_actuales / self.capacidad_maxima
        llenos = int(porcentaje * 10)
        return "[" + "█" * llenos + "░" * (10 - llenos) + "]"

    # Implementa el método __str__ para mostrar información del servidor de manera legible.
    def __str__(self):
        barra = self._barra_carga()
        return (
            f"  Servidor #{self.id} | {self.estado.value:<18} | "
            f"Carga: {barra} {self.peticiones_actuales}/{self.capacidad_maxima} | "
            f"Procesadas: {self.peticiones_procesadas} | Peso: {self.peso}"
        )