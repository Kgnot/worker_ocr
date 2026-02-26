import logging

from application.pipeline.pipeline_contexto import PipelineContexto
from application.pipeline.step import Step

logger = logging.getLogger(__name__)


class Pipeline:
    """
    Ejecuta una secuencia de Steps en orden, pasando un PipelineContexto compartido.
    Si algún step lanza una excepción el pipeline se detiene y la propaga.
    """

    def __init__(self, steps: list[Step]) -> None:
        self._steps = steps

    async def ejecutar(self, contexto: PipelineContexto) -> None:
        for step in self._steps:
            logger.debug("Pipeline ejecutando step: %s", type(step).__name__)
            await step.ejecutar(contexto)
