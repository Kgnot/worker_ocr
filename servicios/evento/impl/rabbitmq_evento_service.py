import asyncio
import logging
import os

from aio_pika import connect_robust
from servicios.evento.i.evento_service import EventoService

logger = logging.getLogger(__name__)

COLA_IMAGEN = "mensajes.imagen"
COLA_TEXTO = "mensajes.texto"


class RabbitMQEventoService(EventoService):
    _RETRY_COUNT = 0
    _MAX_RETRIES = 10
    _RABBITMQ_URL = os.getenv("RABBITMQ_URL")

    def __init__(self):
        self._connection = None

    async def connect(self) -> None:
        while self._RETRY_COUNT < self._MAX_RETRIES:
            logger.info("Intentando conectar a RabbitMQ (intento %d/%d)", self._RETRY_COUNT + 1, self._MAX_RETRIES)
            try:
                conection = await connect_robust(
                    self._RABBITMQ_URL,
                    timeout=60,
                    heartbeat=60,
                    fail_fast=True,
                    connection_attempts=5,
                    retry_delay=5,
                )

                logger.info("Conexión a RabbitMQ establecida")
                self._connection = conection
                return
            except Exception as e:
                logger.error("Error al conectar a RabbitMQ: %s", e)
                self._RETRY_COUNT += 1
                if self._RETRY_COUNT < self._MAX_RETRIES:
                    wait_time = 10 * self._RETRY_COUNT  # Aumenta progresivamente
                    logger.info(f"Reintentando en {wait_time} segundos...")
                    await asyncio.sleep(wait_time)
                else:
                    logger.critical("No se pudo conectar a RabbitMQ después de %d intentos", self._MAX_RETRIES)
                    raise
