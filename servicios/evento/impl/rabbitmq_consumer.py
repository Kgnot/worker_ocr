import asyncio
import logging

from aio_pika.abc import AbstractRobustConnection

from servicios.evento.impl.mensaje_imagen_handler import MensajeImagenHandler

logger = logging.getLogger(__name__)

COLA_IMAGEN = "mensajes.imagen"


class RabbitMQConsumer:
    """
    Abre el canal, declara la cola, configura el prefetch y mantiene
    el loop de consumo. No sabe nada de lógica de negocio ni de errores
    de dominio: delega cada mensaje al MensajeImagenHandler.
    """

    def __init__(self, connection: AbstractRobustConnection, handler: MensajeImagenHandler) -> None:
        self._connection = connection
        self._handler = handler

    async def iniciar(self) -> None:
        channel = await self._connection.channel()
        await channel.set_qos(prefetch_count=1)

        queue = await channel.declare_queue(COLA_IMAGEN, durable=True)
        logger.info("Esperando mensajes en la cola '%s'...", COLA_IMAGEN)

        await queue.consume(self._handler.handle)  # type: ignore[arg-type]

        # Mantener el worker corriendo hasta recibir señal de cierre
        await asyncio.Future()

