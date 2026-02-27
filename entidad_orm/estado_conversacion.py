from enum import Enum


class EstadoConversacion(Enum):
    """
    Enum para representar los estados de una conversación.
    """
    ACTIVA = "ACTIVA"
    EXPIRADA = "EXPIRADA"
    PROCESANDO = "PROCESANDO"
    FINALIZADA = "FINALIZADA"

class TipoAggregate(Enum):
    CONVERSACION = "CONVERSACION"


class TipoEventoOutbox(Enum):
    CONVERSACION_EXPIRADA = "CONVERSACION_EXPIRADA"
    CONVERSACION_FINALIZADA = "CONVERSACION_FINALIZADA"