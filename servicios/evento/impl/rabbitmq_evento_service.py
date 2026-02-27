import asyncio
import logging
import os

from aio_pika import connect_robust
from aio_pika.abc import AbstractRobustConnection

from servicios.evento.i.evento_service import EventoService
from servicios.evento.i.mensaje_handler import MensajeHandler

logger = logging.getLogger(__name__)

_BACKOFF_BASE    = 2      # segundos base para backoff exponencial
_BACKOFF_MAX     = 60     # tope máximo entre reintentos
_BACKOFF_FACTOR  = 2      # multiplicador exponencial


class RabbitMQEventoService(EventoService):
    """
    Gestión del ciclo de vida de la conexión RabbitMQ.
    Reconexión indefinida con backoff exponencial con tope.
    """

    def __init__(self):
        self._connection: AbstractRobustConnection | None = None
        self._rabbitmq_url: str = os.getenv("RABBITMQ_URL")
        self._retry_count: int = 0                          # instancia, no clase

    @property
    def connection(self) -> AbstractRobustConnection:
        if self._connection is None:
            raise RuntimeError("Debe llamar a connect() antes de usar la conexión")
        return self._connection

    async def connect(self) -> None:
        """
        Intenta conectar indefinidamente con backoff exponencial.
        2s → 4s → 8s → 16s → 32s → 60s → 60s → 60s ...
        No tiene límite de reintentos — si RabbitMQ vuelve, el worker se recupera solo.
        """
        while True:
            logger.info("Intentando conectar a RabbitMQ (intento %d)", self._retry_count + 1)
            try:
                self._connection = await connect_robust(
                    self._rabbitmq_url,
                    timeout=60,
                    heartbeat=60,
                )
                self._retry_count = 0   # resetear en conexión exitosa
                logger.info("Conexión a RabbitMQ establecida")
                return
            except Exception as exc:
                self._retry_count += 1
                wait = min(_BACKOFF_BASE * (_BACKOFF_FACTOR ** (self._retry_count - 1)), _BACKOFF_MAX)
                logger.error(
                    "Error al conectar a RabbitMQ: %s — reintentando en %ds (intento %d)",
                    exc, wait, self._retry_count,
                )
                await asyncio.sleep(wait)

    async def suscribir(self, handler: MensajeHandler) -> None:
        from servicios.evento.impl.rabbitmq_consumer import RabbitMQConsumer
        consumer = RabbitMQConsumer(self.connection, handler)
        await consumer.iniciar()

    async def close(self) -> None:
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            logger.info("Conexión a RabbitMQ cerrada")