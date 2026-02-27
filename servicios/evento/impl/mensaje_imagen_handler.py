import json
import logging

import sqlalchemy.exc
from aio_pika import IncomingMessage

from application.error.exceptions import ImagenNoDisponibleError, DatosExtraidosNoEncontradoError
from dto.payload_message import PayloadMessage
from entidad_orm.datos_extraidos_fuente import FuenteDatosExtraidos
from servicios.evento.i.mensaje_handler import MensajeHandler

logger = logging.getLogger(__name__)


class MensajeImagenHandler(MensajeHandler):

    def __init__(self, use_case) -> None:
        self._use_case = use_case

    async def handle(self, message: IncomingMessage) -> None:
        try:
            body = json.loads(message.body.decode("utf-8"))
            payload = PayloadMessage(
                id_datos_extraidos=body["id_datos_extraidos"],
                fuente=FuenteDatosExtraidos[body.get("fuente", "VISION")],
                mensaje_texto=body.get("mensaje_texto", ""),
                image_id=body.get("image_id", ""),
                caption=body.get("caption", ""),
            )
            logger.debug("Procesando mensaje imagen | payload=%s", payload)
            await self._use_case.ejecutar(payload)
            await message.ack()

        except (KeyError, json.JSONDecodeError) as e:
            # Mensaje malformado: descartar sin reencolar, no tiene solución
            logger.error("Mensaje inválido, se descarta | error=%s body=%s", e, message.body)
            await message.ack()

        except ImagenNoDisponibleError as e:
            # La imagen ya no existe en el proveedor (404, timeouts agotados).
            # Reencolar sería un loop infinito: se descarta con ack.
            # TODO: Al integrar New Relic, emitir notice_error aquí con e.image_id
            #       y e.motivo para trazabilidad en el dashboard.
            logger.warning(
                "Imagen no disponible, mensaje descartado | image_id=%s motivo=%s",
                e.image_id, e.motivo,
            )
            await message.ack()

        except DatosExtraidosNoEncontradoError as e:
            # El registro referenciado no existe en la DB: el evento llegó huérfano.
            # No es recuperable reencolando. Se descarta con ack.
            # TODO: Al integrar New Relic, emitir notice_error aquí con e.id_datos_extraidos.
            logger.error(
                "Registro DatosExtraidos no encontrado, mensaje descartado | id=%s",
                e.id_datos_extraidos,
            )
            await message.ack()

        except sqlalchemy.exc.ProgrammingError as e:
            # Error de esquema de DB (columna/tabla inexistente, tipo incorrecto).
            # NO transitorio: reencolar generaría un loop infinito hasta aplicar la migración.
            # TODO: Al integrar New Relic, emitir notice_error aquí como alerta crítica.
            logger.critical(
                "Error de esquema de DB — ORM desalineado con la tabla. "
                "Aplica la migración pendiente. Mensaje descartado | error=%s",
                e.orig,
            )
            await message.ack()

        except Exception:
            # reencolamos el error
            logger.exception(
                "Error inesperado procesando mensaje, se reencola",
            )
            await message.nack(requeue=True)
