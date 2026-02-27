import logging

from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step
from servicios.datos_extraidos.i.datos_extraidos_service import DatosExtraidosService
from servicios.datos_extraidos.resultado_ocr_dto import ResultadoOcrDto

logger = logging.getLogger(__name__)


class PersistirDatosStep(Step):

    def __init__(self, servicio: DatosExtraidosService) -> None:
        self._servicio = servicio

    async def ejecutar(self, contexto: PipelineContexto) -> None:
        resultado = ResultadoOcrDto(
            lugar_foto=contexto.lugar_foto,
            estado_banco=contexto.estado_banco,
            indice=contexto.indice,
            fecha_foto=contexto.fecha_foto,
            altitud=contexto.altitud,
            velocidad=contexto.velocidad,
            residencia=contexto.residencia,
            url_foto=contexto.url_foto,
            texto_original=contexto.caption or None,
        )

        self._servicio.actualizar_resultado_ocr(
            contexto.id_datos_extraidos,
            resultado,
        )

        logger.info(
            "Datos persistidos | datos_extraidos=%s",
            contexto.id_datos_extraidos,
        )
