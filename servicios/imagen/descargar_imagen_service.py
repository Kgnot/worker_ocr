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

logger = logging.getLogger(__name__)

_REINTENTOS_IMAGEN = retry(
    retry=retry_if_exception_type((httpx.ReadTimeout, httpx.ConnectError, httpx.ConnectTimeout)),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    before_sleep=before_sleep_log(logger, logging.WARNING),  # type: ignore[arg-type]
    reraise=True,
)

token = os.getenv("TOKEN_WH")


class DescargarImagenService:
    def __init__(self):
        self.uri = "https://gate.whapi.cloud/media/"
        self.headers = {"Authorization": f"Bearer {token}"}

    async def descargar_imagen(self, imagen_id: str) -> bytes | None:
        try:
            return await self._descargar_imagen_con_reintento(imagen_id)
        except (httpx.ReadTimeout, httpx.ConnectError, httpx.ConnectTimeout) as exc:
            logger.error(
                "No se pudo descargar la imagen %s tras varios reintentos: %s",
                imagen_id, exc,
            )
            return None

    @_REINTENTOS_IMAGEN
    async def _descargar_imagen_con_reintento(self, image_id: str) -> bytes | None:
        url = self.uri + image_id
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, headers=self.headers)
            if response.status_code == 200:
                return response.content
            logger.warning("Descarga imagen HTTP %s para %s", response.status_code, url)
            return None

