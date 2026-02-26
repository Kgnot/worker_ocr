import logging

from application.error.exceptions import ImagenNoDisponibleError
from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step
from servicios.imagen.descargar_imagen_service import DescargarImagenService

logger = logging.getLogger(__name__)


class DescargarImagenStep(Step):
    """
    Descarga la imagen de whapi.cloud usando contexto.image_id
    y deposita los bytes en contexto.imagen_bytes.
    Lanza ImagenNoDisponibleError si la descarga falla (404, timeouts, etc.).
    """

    def __init__(self, service: DescargarImagenService) -> None:
        self._service = service

    async def ejecutar(self, contexto: PipelineContexto) -> None:
        logger.info("Descargando imagen | image_id=%s", contexto.image_id)

        resultado = await self._service.descargar_imagen(contexto.image_id)

        if not resultado.success:
            raise ImagenNoDisponibleError(
                image_id=contexto.image_id,
                motivo=resultado.error or "desconocido",
            )

        contexto.imagen_bytes = resultado.data
        logger.debug("Imagen descargada | tamaño=%d bytes", len(resultado.data))
