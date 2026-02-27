from dataclasses import dataclass
from entidad_orm.datos_extraidos_fuente import FuenteDatosExtraidos


@dataclass
class PayloadMessage:
    """
    Mensaje que recibe el worker desde RabbitMQ.
    """
    id_datos_extraidos: str
    fuente: FuenteDatosExtraidos
    mensaje_texto: str = ""
    image_id: str = ""  # ID en whapi.cloud — el worker OCR descarga
    caption: str = ""  # Texto que acompaña la imagen (si existe)
