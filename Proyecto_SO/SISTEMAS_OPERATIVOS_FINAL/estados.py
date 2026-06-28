# ============================================================
#  estados.py
#  Contiene todas las enumeraciones del sistema
# ============================================================

from enum import Enum


class EstadoServidor(Enum):
    ACTIVO   = "🟢 ACTIVO"
    SATURADO = "🟡 SATURADO"
    CAIDO    = "🔴 CAÍDO"


class AlgoritmoBalanceo(Enum):
    ROUND_ROBIN          = "Round Robin"
    LEAST_CONNECTIONS    = "Least Connections"
    WEIGHTED_ROUND_ROBIN = "Weighted Round Robin"


class TipoFallo(Enum):
    SOBRECARGA  = "Sobrecarga de peticiones"
    HARDWARE    = "Fallo de hardware"
    SOFTWARE    = "Error de software"
    CIBERATAQUE = "Ciberataque (DDoS)"