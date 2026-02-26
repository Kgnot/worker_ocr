import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Boolean, UniqueConstraint, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy.sql.sqltypes import DateTime, Text, JSON

from entidad_orm.datos_extraidos_fuente import FuenteDatosExtraidos
from entidad_orm.usuario_identificador_externo import IdentificadorExternoUsuario

Base = declarative_base()


def _now():
    return datetime.now(tz=timezone.utc)


class UsuarioModel(Base):
    """
    Representa el usuario que llega al mensaje.
    El celular es único y se indexa para búsquedas rápidas.
    """
    __tablename__ = 'usuarios'
    __table_args__ = (
        UniqueConstraint('canal', 'identificador_externo', name='uq_usuario_canal_identificador'),
    )

    id_usuario = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String, nullable=False)
    canal = Column(
        Enum(IdentificadorExternoUsuario, values_callable=lambda e: [m.name for m in e]),
        nullable=False,
    )
    identificador_externo = Column(String, nullable=False)
    conversaciones = relationship("ConversacionModel", back_populates="usuario")


class ConversacionModel(Base):
    """
    Representa una conversación entre un usuario y el sistema.
    """
    __tablename__ = "conversaciones"

    id_conversacion = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(UUID(as_uuid=True), ForeignKey("usuarios.id_usuario"), nullable=False)
    fecha_inicio = Column(DateTime(timezone=True), default=_now)
    ultima_interaccion = Column(DateTime(timezone=True), default=_now)

    usuario = relationship("UsuarioModel", back_populates="conversaciones")
    datos_extraidos = relationship("DatosExtraidosModel", back_populates="conversacion")


class DatosExtraidosModel(Base):
    """
    Un registro por extracción (puede ser vision, pln o mixto).
    """
    __tablename__ = "datos_extraidos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    id_conversacion = Column(
        UUID(as_uuid=True),
        ForeignKey("conversaciones.id_conversacion"),
        index=True,
        nullable=False,
    )
    timestamp = Column(DateTime(timezone=True), default=_now)
    fuente = Column(
        Enum(FuenteDatosExtraidos, values_callable=lambda e: [m.name for m in e]),
        nullable=False,
    )
    analizada = Column(Boolean, default=False)

    # ── Datos de visión ────────────────────────────────────────────────────────
    lugar_foto = Column(String, nullable=True)
    estado_banco = Column(String, nullable=True)
    indice = Column(String, nullable=True)
    fecha_foto = Column(DateTime(timezone=True), nullable=True)
    altitud = Column(String, nullable=True)
    velocidad = Column(String, nullable=True)
    residencia = Column(String, nullable=True)
    url_foto = Column(String, nullable=True)
    # ── Datos de texto / PLN ───────────────────────────────────────────────────
    texto_original = Column(Text, nullable=True)
    lugar_texto = Column(String, nullable=True)
    entidad = Column(String, nullable=True)
    cod_cajero = Column(String, nullable=True)

    # ── Metadatos extra ────────────────────────────────────────────────────────
    metadata_json = Column(JSON, nullable=True, default=dict)

    conversacion = relationship("ConversacionModel", back_populates="datos_extraidos")
