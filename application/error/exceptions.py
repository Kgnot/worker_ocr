class ImagenNoDisponibleError(Exception):
    """
    Se lanza cuando una imagen no puede ser descargada (404, timeouts agotados, etc.).
    Es un error de negocio esperado: la imagen simplemente ya no está disponible
    en el proveedor externo.

    Se diferencia de un error inesperado (DB caída, OCR roto) para que el consumer
    pueda decidir si reencolar o descartar el mensaje.
    """

    def __init__(self, image_id: str, motivo: str = "") -> None:
        self.image_id = image_id
        self.motivo = motivo
        super().__init__(f"Imagen no disponible | image_id={image_id!r} motivo={motivo!r}")


class DatosExtraidosNoEncontradoError(Exception):
    """
    Se lanza cuando el registro DatosExtraidos referenciado en el payload
    no existe en la base de datos.
    Es un error de negocio no recuperable: reencolar no tiene sentido.
    """

    def __init__(self, id_datos_extraidos: str) -> None:
        self.id_datos_extraidos = id_datos_extraidos
        super().__init__(f"DatosExtraidos no encontrado | id={id_datos_extraidos!r}")



