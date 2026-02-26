from abc import ABC, abstractmethod

from servicios.evento.i.mensaje_handler import MensajeHandler


class EventoService(ABC):
    """
    Contrato para cualquier implementación de transporte de eventos.

    Solo gestiona el ciclo de vida de la conexión y la suscripción a mensajes.
    No conoce lógica de dominio ni use_cases: delega el procesamiento
    de cada mensaje al MensajeHandler recibido.
    """

    @abstractmethod
    async def connect(self) -> None:
        """Establece conexión con el sistema de eventos."""
        ...

    @abstractmethod
    async def suscribir(self, handler: MensajeHandler) -> None:
        """
        Suscribe al canal de eventos y delega cada mensaje entrante al handler.
        Bloquea hasta recibir señal de cierre.
        """
        ...

    @abstractmethod
    async def close(self) -> None:
        """Cierra la conexión con el sistema de eventos."""
        ...
