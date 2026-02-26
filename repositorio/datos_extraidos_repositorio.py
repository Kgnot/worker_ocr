import logging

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

