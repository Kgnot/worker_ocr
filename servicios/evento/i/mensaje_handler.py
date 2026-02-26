from abc import ABC, abstractmethod


class MensajeHandler(ABC):

    @abstractmethod
    async def handle(self, message) -> None:
        """Procesa el mensaje recibido del bus de eventos."""
        ...

