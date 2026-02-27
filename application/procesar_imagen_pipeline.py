import logging

from application.pipeline.pipeline import Pipeline
from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step
from application.procesar_imagen_use_case import ProcesarImagenUseCase
from dto.payload_message import PayloadMessage

logger = logging.getLogger(__name__)


class ProcesarImagenPipeline(ProcesarImagenUseCase):
    """
    Implementación del caso de uso mediante un pipeline de steps.

    El contexto inicial se construye a partir del PayloadMessage y fluye
    a través de cada step en orden:
        1. DescargarImagenStep  → rellena imagen_bytes
        2. OcrStep              → rellena campos OCR
        3. PersistirDatosStep   → persiste el resultado en la DB
    """

    def __init__(self, steps: list[Step]) -> None:
        self._pipeline = Pipeline(steps)

    async def ejecutar(self, payload: PayloadMessage) -> None:
        logger.info(
            "Iniciando pipeline de imagen | datos_extraidos=%s image_id=%s",
            payload.id_datos_extraidos,
            payload.image_id,
        )

        contexto = PipelineContexto(
            id_datos_extraidos=payload.id_datos_extraidos,
            image_id=payload.image_id,
            fuente=payload.fuente,
            caption=payload.caption,
        )

        await self._pipeline.ejecutar(contexto)

        logger.info(
            "Pipeline completado | datos_extraidos=%s",
            payload.id_datos_extraidos,
        )
