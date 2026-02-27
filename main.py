import asyncio
import logging

from config.logging_configuration import LoggingConfiguration
from config.settings import Settings
from application.procesar_imagen_pipeline import ProcesarImagenPipeline
from application.steps.descargar_imagen_step import DescargarImagenStep
from application.steps.ocr_step import OcrStep
from application.steps.persistir_datos_step import PersistirDatosStep
from repositorio.datos_extraidos_repositorio import DatosExtraidosRepositorio
from servicios.datos_extraidos.impl.datos_extraidos_service_impl import DatosExtraidosServiceImpl
from servicios.evento.impl.mensaje_imagen_handler import MensajeImagenHandler
from servicios.evento.impl.rabbitmq_evento_service import RabbitMQEventoService
from servicios.imagen.descargar_imagen_service import DescargarImagenService
from servicios.ocr.ocr_service import OcrCajeroService

logger = logging.getLogger(__name__)


async def main() -> None:
    # ── Configuración ──────────────────────────────────────────────────────────
    settings = Settings.load()
    LoggingConfiguration.configure(settings.log_level)

    logger.info("Iniciando worker OCR | profile=%s", settings.profile)

    # ── Dependencias de dominio ────────────────────────────────────────────────
    repositorio = DatosExtraidosRepositorio()
    datos_extraidos_service = DatosExtraidosServiceImpl(repositorio)

    use_case = ProcesarImagenPipeline(steps=[
        DescargarImagenStep(DescargarImagenService()),
        OcrStep(OcrCajeroService()),
        PersistirDatosStep(datos_extraidos_service),
    ])

    # ── Infraestructura de eventos ─────────────────────────────────────────────
    evento_service = RabbitMQEventoService()
    handler = MensajeImagenHandler(use_case)

    try:
        await evento_service.connect()
        await evento_service.suscribir(handler)
    except KeyboardInterrupt:
        logger.info("Interrupción recibida, cerrando worker...")
    finally:
        await evento_service.close()
        logger.info("Worker OCR detenido")


if __name__ == "__main__":
    asyncio.run(main())
