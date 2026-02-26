from abc import ABC, abstractmethod

from dto.payload_message import PayloadMessage


class ProcesarImagenUseCase(ABC):
    """
    Contrato para el caso de uso de procesamiento de imagen.
    Recibe un PayloadMessage y orquesta el flujo completo.
    """

    @abstractmethod
    async def ejecutar(self, payload: PayloadMessage) -> None: ...

