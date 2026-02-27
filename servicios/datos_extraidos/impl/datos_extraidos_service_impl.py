import logging
from contextlib import closing

from entidad_orm.database.database import SessionLocal
from application.error.exceptions import DatosExtraidosNoEncontradoError
from repositorio.datos_extraidos_repositorio import DatosExtraidosRepositorio
from servicios.datos_extraidos.i.datos_extraidos_service import DatosExtraidosService
from servicios.datos_extraidos.resultado_ocr_dto import ResultadoOcrDto

logger = logging.getLogger(__name__)


class DatosExtraidosServiceImpl(DatosExtraidosService):
    """
    Implementación que coordina el repositorio con la sesión de base de datos
    para actualizar los campos OCR de un DatosExtraidos existente.
    """

    def __init__(self, repositorio: DatosExtraidosRepositorio) -> None:
        self._repositorio = repositorio

    def actualizar_resultado_ocr(
        self,
        id_datos_extraidos: str,
        resultado: ResultadoOcrDto,
    ) -> None:
        with closing(SessionLocal()) as db:
            datos = self._repositorio.buscar_por_id(db, id_datos_extraidos)
            if datos is None:
                raise DatosExtraidosNoEncontradoError(id_datos_extraidos)

            # ── Datos de visión ────────────────────────────────────────────────
            datos.lugar_foto    = resultado.lugar_foto
            datos.estado_banco  = resultado.estado_banco
            datos.indice        = resultado.indice
            datos.fecha_foto    = resultado.fecha_foto
            datos.altitud       = resultado.altitud
            datos.velocidad     = resultado.velocidad
            datos.residencia    = resultado.residencia
            datos.url_foto      = resultado.url_foto
            # ── Datos de texto / PLN ───────────────────────────────────────────
            datos.texto_original = resultado.texto_original
            datos.lugar_texto    = resultado.lugar_texto
            datos.entidad        = resultado.entidad
            datos.cod_cajero     = resultado.cod_cajero

            self._repositorio.actualizar_ocr(db, datos)

            logger.info(
                "Resultado OCR aplicado | datos_extraidos=%s",
                id_datos_extraidos,
            )
