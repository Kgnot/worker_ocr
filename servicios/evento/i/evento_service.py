from abc import ABC, abstractmethod


class EventoService(ABC):

    @abstractmethod
    def connect(self) -> None:
        """Establece conexión con el sistema de eventos"""
        ...
