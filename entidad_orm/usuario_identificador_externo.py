from enum import Enum


class IdentificadorExternoUsuario(Enum):
    """
    Enum para representar los identificadores externos de usuario.
    """
    WHATSAPP = "WHATSAPP"
    TELEGRAM = "TELEGRAM"
    SLACK = "SLACK"
