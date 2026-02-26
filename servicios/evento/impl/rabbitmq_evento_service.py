import asyncio
import logging
import os

from aio_pika import connect_robust
from aio_pika.abc import AbstractRobustConnection

from servicios.evento.i.evento_service import EventoService
from servicios.evento.i.mensaje_handler import MensajeHandler

logger = logging.getLogger(__name__)


class RabbitMQEventoService(EventoService):
    """
    gestión del ciclo de vida de la conexión RabbitMQ.
    """

    _RETRY_COUNT = 0
    _MAX_RETRIES = 10
    _RABBITMQ_URL = os.getenv("RABBITMQ_URL")

    def __init__(self):
        self._connection: AbstractRobustConnection | None = None

    @property
    def connection(self) -> AbstractRobustConnection:
        if self._connection is None:
            raise RuntimeError("Debe llamar a connect() antes de usar la conexión")
        return self._connection

    async def connect(self) -> None:
        while self._RETRY_COUNT < self._MAX_RETRIES:
            logger.info("Intentando conectar a RabbitMQ (intento %d/%d)", self._RETRY_COUNT + 1, self._MAX_RETRIES)
            try:
                self._connection = await connect_robust(
                    self._RABBITMQ_URL,
                    timeout=60,
                    heartbeat=60,
                    fail_fast=True,
                    connection_attempts=5,
                    retry_delay=5,
                )
                logger.info("Conexión a RabbitMQ establecida")
                return
            except Exception as e:
                logger.error("Error al conectar a RabbitMQ: %s", e)
                self._RETRY_COUNT += 1
                if self._RETRY_COUNT < self._MAX_RETRIES:
                    wait_time = 10 * self._RETRY_COUNT
                    logger.info("Reintentando en %d segundos...", wait_time)
                    await asyncio.sleep(wait_time)
                else:
                    logger.critical("No se pudo conectar a RabbitMQ después de %d intentos", self._MAX_RETRIES)
                    raise

    async def suscribir(self, handler: MensajeHandler) -> None:
        from servicios.evento.impl.rabbitmq_consumer import RabbitMQConsumer
        consumer = RabbitMQConsumer(self.connection, handler)
        await consumer.iniciar()

    async def close(self) -> None:
        if self._connection and not self._connection.is_closed:
            await self._connection.close()
            logger.info("Conexión a RabbitMQ cerrada")
