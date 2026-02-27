from dataclasses import dataclass, field
from datetime import datetime

from entidad_orm.datos_extraidos_fuente import FuenteDatosExtraidos


@dataclass
class PipelineContexto:
    """
    Contexto compartido que fluye a través de los steps del pipeline.

    Los campos de entrada se populan antes de ejecutar el pipeline.
    Los campos de salida los va completando cada step en orden.
    """

    # ── Entrada (desde PayloadMessage) ────────────────────────────────────────
    id_datos_extraidos: str
    image_id: str
    fuente: FuenteDatosExtraidos
    caption: str = ""

    # ── Salida step 1: DescargarImagenStep ────────────────────────────────────
    imagen_bytes: bytes | None = field(default=None, repr=False)

    # ── Salida step 2: OcrStep ────────────────────────────────────────────────
    lugar_foto: str | None = None
    estado_banco: str | None = None
    indice: str | None = None
    fecha_foto: datetime | None = None
    altitud: str | None = None
    velocidad: str | None = None
    residencia: str | None = None
    url_foto: str | None = None

