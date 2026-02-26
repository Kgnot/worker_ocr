from abc import ABC, abstractmethod

from application.pipeline.pipeline_contexto import PipelineContexto


class Step(ABC):
    """
    Unidad atómica de procesamiento dentro de un pipeline.

    Recibe un PipelineContexto mutable donde cada step puede leer
    lo que el anterior dejó y escribir su propio resultado.
    """

    @abstractmethod
    async def ejecutar(self, contexto: PipelineContexto) -> None:
        """Ejecuta el paso modificando el contexto in-place."""
        ...
