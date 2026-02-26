import logging
from datetime import datetime, timezone

from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step
from servicios.ocr.ocr_service import OcrCajeroService

logger = logging.getLogger(__name__)


class OcrStep(Step):
    """
    Lee contexto.imagen_bytes, aplica OCR y mapea el resultado
    directamente sobre los campos del contexto.
    """

    def __init__(self, service: OcrCajeroService) -> None:
        self._service = service

    async def ejecutar(self, contexto: PipelineContexto) -> None:
        logger.info("Aplicando OCR | image_id=%s", contexto.image_id)

        resultado = self._service.extraer(contexto.imagen_bytes)
        logger.debug("OCR completado | resultado=%s", resultado)

        contexto.lugar_foto   = resultado.get("lugarFoto")
        contexto.estado_banco = resultado.get("estadoBanco")
        contexto.indice       = resultado.get("indice")
        contexto.altitud      = resultado.get("altitud")
        contexto.velocidad    = resultado.get("velocidad")
        contexto.residencia   = resultado.get("residencia")
        contexto.url_foto     = resultado.get("url_foto")
        contexto.fecha_foto   = self._parsear_fecha(resultado.get("fecha_foto"))

    @staticmethod
    def _parsear_fecha(raw: str | None) -> datetime | None:
        if not raw:
            return None
        try:
            clean = raw.replace("a. m.", "AM").replace("p. m.", "PM").strip()
            return datetime.strptime(clean, "%d/%m/%Y %H:%M:%S %p").replace(
                tzinfo=timezone.utc
            )
        except (ValueError, TypeError):
            logger.warning("No se pudo parsear fecha_foto: %s", raw)
            return None

