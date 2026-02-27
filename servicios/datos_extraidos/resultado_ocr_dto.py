from dataclasses import dataclass
from datetime import datetime


@dataclass
class ResultadoOcrDto:
    # ── Datos de visión ────────────────────────────────────────────────────────
    lugar_foto: str | None = None
    estado_banco: str | None = None
    indice: str | None = None
    fecha_foto: datetime | None = None
    altitud: str | None = None
    velocidad: str | None = None
    residencia: str | None = None
    url_foto: str | None = None

    # ── Datos de texto / PLN ───────────────────────────────────────────────────
    texto_original: str | None = None
    lugar_texto: str | None = None
    entidad: str | None = None
    cod_cajero: str | None = None

