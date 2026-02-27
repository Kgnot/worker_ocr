import logging

from application.error.exceptions import DatosExtraidosNoEncontradoError
from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step
from entidad_orm.database.database import get_db
from repositorio.datos_extraidos_repositorio import DatosExtraidosRepositorio

logger = logging.getLogger(__name__)


class PersistirDatosStep(Step):
    """
    Busca el registro DatosExtraidos por su ID, le asigna los campos OCR
    del contexto y persiste la actualización.

    El registro ya existe en la DB (creado por el servicio que emitió el evento).
    El worker solo lo enriquece con los resultados del OCR.
    """

    def __init__(self, repositorio: DatosExtraidosRepositorio) -> None:
        self._repositorio = repositorio

    async def ejecutar(self, contexto: PipelineContexto) -> None:
        db_gen = get_db()
        db = next(db_gen)
        try:
            datos = self._repositorio.buscar_por_id(db, contexto.id_datos_extraidos)
            if datos is None:
                raise DatosExtraidosNoEncontradoError(contexto.id_datos_extraidos)

            datos.lugar_foto = contexto.lugar_foto
            datos.estado_banco = contexto.estado_banco
            datos.indice = contexto.indice
            datos.fecha_foto = contexto.fecha_foto
            datos.altitud = contexto.altitud
            datos.velocidad = contexto.velocidad
            datos.residencia = contexto.residencia
            datos.url_foto = contexto.url_foto
            datos.texto_original = contexto.caption or None
            datos.analizada = True

            self._repositorio.actualizar_ocr(db, datos)
        finally:
            try:
                next(db_gen)
            except StopIteration:
                pass

        logger.info(
            "Datos persistidos | datos_extraidos=%s",
            contexto.id_datos_extraidos,
        )
