import logging
import uuid

from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step
from entidad_orm.database.database import get_db
from entidad_orm.modelos_sqlalchemy import DatosExtraidosModel
from repositorio.datos_extraidos_repositorio import DatosExtraidosRepositorio

logger = logging.getLogger(__name__)


class PersistirDatosStep(Step):
    """
    Lee los campos de OCR del contexto, construye un DatosExtraidosModel
    y lo persiste en la base de datos.
    """

    def __init__(self, repositorio: DatosExtraidosRepositorio) -> None:
        self._repositorio = repositorio

    async def ejecutar(self, contexto: PipelineContexto) -> None:
        datos = DatosExtraidosModel(
            id_conversacion=uuid.UUID(contexto.id_conversacion),
            fuente=contexto.fuente,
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

        db_gen = get_db()
        db = next(db_gen)
        try:
            self._repositorio.guardar(db, datos)
        finally:
            try:
                next(db_gen)
            except StopIteration:
                pass

        logger.info(
            "Datos persistidos | conversacion=%s datos_id=%s",
            contexto.id_conversacion,
            datos.id,
        )
