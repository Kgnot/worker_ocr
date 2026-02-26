from enum import Enum


class IdentificadorExternoUsuario(Enum):
    """
    Enum para representar los identificadores externos de usuario.
    """
    WHATSAPP = "whatsapp"
    TELEGRAM = "telegram"
    SLACK = "slack"
