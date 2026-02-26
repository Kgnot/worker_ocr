import logging
import os

import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

from application.error.result import Result

logger = logging.getLogger(__name__)

_REINTENTOS_IMAGEN = retry(
    retry=retry_if_exception_type((httpx.ReadTimeout, httpx.ConnectError, httpx.ConnectTimeout)),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    before_sleep=before_sleep_log(logger, logging.WARNING),  # type: ignore[arg-type]
    reraise=True,
)


class DescargarImagenService:
    def __init__(self):
        # Token leído en runtime para garantizar que el .env ya está cargado
        token = os.getenv("TOKEN_WH")
        self.uri = "https://gate.whapi.cloud/media/"
        self.headers = {"Authorization": f"Bearer {token}"}

    async def descargar_imagen(self, imagen_id: str) -> Result[bytes]:
        """
        Descarga la imagen e informa el resultado con el patrón Result.

        Returns:
            Result.ok(bytes)  → descarga exitosa
            Result.fail(msg)  → fallo esperado (404, timeouts agotados, etc.)

        TODO: Al integrar New Relic, emitir notice_error en el bloque fail
              con el image_id y el motivo para trazabilidad en el dashboard.
        """
        try:
            data = await self._descargar_imagen_con_reintento(imagen_id)
            if data is None:
                return Result.fail(f"HTTP no-200 para image_id={imagen_id!r}")
            return Result.ok(data)
        except (httpx.ReadTimeout, httpx.ConnectError, httpx.ConnectTimeout) as exc:
            logger.error(
                "No se pudo descargar la imagen %s tras varios reintentos: %s",
                imagen_id, exc,
            )
            return Result.fail(f"Timeout/conexión tras reintentos para image_id={imagen_id!r}: {exc}")

    @_REINTENTOS_IMAGEN
    async def _descargar_imagen_con_reintento(self, image_id: str) -> bytes | None:
        url = self.uri + image_id
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.content
            logger.warning("Descarga imagen HTTP %s para %s", response.status_code, url)
            return None

