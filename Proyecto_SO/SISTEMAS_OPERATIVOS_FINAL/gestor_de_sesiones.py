# ============================================================
#  gestor_de_sesiones.py
#  Maneja tokens de sesión para que ningún estudiante
#  pierda su progreso aunque cambie de servidor
# ============================================================

import random
from typing import Optional
from estudiante import Estudiante

#Clase GestorDeSesiones que maneja tokens de sesión para que ningún
# estudiante pierda su progreso aunque cambie de servidor.
class GestorDeSesiones:

    # Inicializa el gestor de sesiones con un diccionario para almacenar sesiones activas.
    def __init__(self):
        self.sesiones_activas: dict = {}  # { estudiante_id: token }

    # Inicia una sesión para un estudiante y devuelve un token único.
    def iniciar_sesion(self, estudiante: Estudiante) -> str:
        token = f"TKN-{estudiante.id:04d}-{random.randint(1000, 9999)}"
        self.sesiones_activas[estudiante.id] = token
        estudiante.sesion_activa = True
        return token

    # Valida si un estudiante tiene una sesión activa.
    def validar_sesion(self, estudiante: Estudiante) -> bool:
        return estudiante.id in self.sesiones_activas

    # Cierra la sesión de un estudiante y elimina su token.
    def cerrar_sesion(self, estudiante: Estudiante):
        if estudiante.id in self.sesiones_activas:
            del self.sesiones_activas[estudiante.id]
            estudiante.sesion_activa = False

# Devuelve el número total de sesiones activas.
    def total_sesiones(self) -> int:
        return len(self.sesiones_activas)