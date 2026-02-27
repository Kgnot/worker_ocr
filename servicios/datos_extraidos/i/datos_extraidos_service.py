from abc import ABC, abstractmethod

from servicios.datos_extraidos.resultado_ocr_dto import ResultadoOcrDto


class DatosExtraidosService(ABC):
    @abstractmethod
    def actualizar_resultado_ocr(
        self,
        id_datos_extraidos: str,
        resultado: ResultadoOcrDto,
    ) -> None:
        ...
