import logging
import uuid

from sqlalchemy.orm import Session

from entidad_orm.modelos_sqlalchemy import DatosExtraidosModel

logger = logging.getLogger(__name__)


class DatosExtraidosRepositorio:
    """
    Repositorio para persistir los datos extraídos del proceso OCR.
    """

    def guardar(self, db: Session, datos: DatosExtraidosModel) -> None:
        """Persiste un registro DatosExtraidosModel en la base de datos."""
        try:
            db.add(datos)
            db.commit()
            db.refresh(datos)
            logger.info("DatosExtraidos guardado con id=%s", datos.id)
        except Exception:
            db.rollback()
            logger.exception("Error al guardar DatosExtraidosModel")
            raise

    def buscar_por_id(self, db: Session, id_datos_extraidos: str) -> DatosExtraidosModel | None:
        """Busca un registro por su UUID. Retorna None si no existe."""
        return db.get(DatosExtraidosModel, uuid.UUID(id_datos_extraidos))

    def actualizar_ocr(self, db: Session, datos: DatosExtraidosModel) -> None:
        """
        Persiste los cambios sobre un registro ya existente (resultado del OCR).
        El objeto debe haber sido cargado en la misma sesión con buscar_por_id.
        """
        try:
            db.commit()
            db.refresh(datos)
            logger.info("DatosExtraidos actualizado con id=%s", datos.id)
        except Exception:
            db.rollback()
            logger.exception("Error al actualizar DatosExtraidosModel id=%s", datos.id)
            raise
