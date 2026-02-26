from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class Result(Generic[T]):
    """
    Patrón Result para representar éxito o fallo sin lanzar excepciones.

    Uso:
        Result.ok(data)       → operación exitosa
        Result.fail("msg")    → operación fallida con descripción del error

    TODO: Integrar con New Relic cuando se habilite.
          En el bloque de fallo se puede llamar a:
              newrelic.agent.notice_error(attributes={"image_id": ..., "error": ...})
          para tener trazabilidad de errores en el dashboard.
    """

    success: bool
    data: T | None = None
    error: str | None = None

    @staticmethod
    def ok(data: "T") -> "Result[T]":
        return Result(success=True, data=data)

    @staticmethod
    def fail(error: str) -> "Result[None]":
        return Result(success=False, error=error)

