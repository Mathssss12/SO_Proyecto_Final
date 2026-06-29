# ============================================================
#  estados.py
#  Contiene todas las enumeraciones del sistema
# ============================================================

from enum import Enum

#Clase EstadoServidor que representa los posibles estados de un servidor web.
class EstadoServidor(Enum):
    ACTIVO   = "🟢 ACTIVO"
    SATURADO = "🟡 SATURADO"
    CAIDO    = "🔴 CAÍDO"

#Clase AlgoritmoBalanceo que representa los algoritmos de balanceo de carga disponibles.
class AlgoritmoBalanceo(Enum):
    ROUND_ROBIN          = "Round Robin"
    LEAST_CONNECTIONS    = "Least Connections"
    WEIGHTED_ROUND_ROBIN = "Weighted Round Robin"

#Clase TipoFallo que representa los tipos de fallos que un servidor web puede experimentar.
class TipoFallo(Enum):
    SOBRECARGA  = "Sobrecarga de peticiones"
    HARDWARE    = "Fallo de hardware"
    SOFTWARE    = "Error de software"
    CIBERATAQUE = "Ciberataque (DDoS)"