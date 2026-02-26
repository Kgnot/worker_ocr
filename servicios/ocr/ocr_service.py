import re
import io

import numpy as np
import pytesseract
from PIL import Image

RECORTE_X     = 0.45
RECORTE_Y     = 0.72
ESCALA        = 4
UMBRAL_BLANCO = 210
PSM           = 6


class OcrCajeroService:

    def __init__(
        self,
        recorte_x: float = RECORTE_X,
        recorte_y: float = RECORTE_Y,
        escala: int = ESCALA,
        umbral_blanco: int = UMBRAL_BLANCO,
        psm: int = PSM,
    ):
        self.recorte_x    = recorte_x
        self.recorte_y    = recorte_y
        self.escala       = escala
        self.umbral_blanco = umbral_blanco
        self.psm          = psm

    # ── Preprocesado ──────────────────────────────────────────────────────────

    def _preprocesar_imagen(self, imagen: Image.Image) -> Image.Image:
        ancho, alto = imagen.size
        recorte = imagen.crop((
            ancho * self.recorte_x, alto * self.recorte_y,
            ancho, alto,
        ))
        grande = recorte.resize(
            (recorte.width * self.escala, recorte.height * self.escala),
            Image.Resampling.LANCZOS,
        )
        gris = grande.convert("L")
        arr  = np.array(gris)
        return Image.fromarray((arr > self.umbral_blanco).astype(np.uint8) * 255)

    # ── Parsers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _parsear_fecha(linea: str) -> str | None:
        if not (re.search(r'\d:\d{2}:\d{2}', linea) and
                re.search(r'[ap]\.?\s*m', linea, re.IGNORECASE)):
            return None
        nums     = re.findall(r'\d+', linea)
        meridiem = 'p. m.' if re.search(r'p\.?\s*m', linea, re.IGNORECASE) else 'a. m.'
        if len(nums) < 6:
            return None
        idx_year = next((i for i, n in enumerate(nums) if len(n) == 4), None)
        if idx_year is None or idx_year < 2:
            return None
        dd, mm, yyyy = nums[idx_year-2], nums[idx_year-1], nums[idx_year]
        hh = nums[idx_year+1] if idx_year+1 < len(nums) else '00'
        mi = nums[idx_year+2] if idx_year+2 < len(nums) else '00'
        ss = nums[idx_year+3] if idx_year+3 < len(nums) else '00'
        return f"{dd}/{mm}/{yyyy} {hh}:{mi}:{ss} {meridiem}"

    @staticmethod
    def _parsear_lugares(lineas: list[str]) -> tuple[str | None, str | None]:
        etiquetas = {'altitud', 'velocidad', 'numero', 'indice', 'maw', 'onw', 'p', 'm', 'a'}
        candidatos = []
        for linea in lineas:
            limpia = re.sub(r'[^A-Za-záéíóúÁÉÍÓÚñÑ\s]', '', linea).strip()
            if len(limpia) > 3 and not set(limpia.lower().split()).intersection(etiquetas):
                candidatos.append(limpia)
        return (
            candidatos[0] if len(candidatos) > 0 else None,
            candidatos[1] if len(candidatos) > 1 else None,
        )

    # ── API pública ───────────────────────────────────────────────────────────

    def extraer(self, imagen_bytes: bytes) -> dict:
        imagen  = Image.open(io.BytesIO(imagen_bytes))
        binaria = self._preprocesar_imagen(imagen)
        texto   = pytesseract.image_to_string(binaria, lang='eng', config=f'--psm {self.psm}')
        lineas  = texto.splitlines()

        fecha = None
        for linea in lineas:
            fecha = self._parsear_fecha(linea)
            if fecha:
                break

        altitud = velocidad = indice = None
        m = re.search(r'Altitud[:\s]*([\d.]+\s*ft)', texto, re.IGNORECASE)
        if m:
            altitud = m.group(1).strip()
        m = re.search(r'Velocidad[:\s]*([\d.]+\s*mi/h)', texto, re.IGNORECASE)
        if m:
            velocidad = m.group(1).strip()
        m = re.search(r'(?:indice|índice)[:\s]*(\d+)', texto, re.IGNORECASE)
        if m:
            indice = m.group(1).strip()

        lugar_foto, residencia = self._parsear_lugares(lineas)

        return {
            "lugarFoto"  : lugar_foto,
            "estadoBanco": None,
            "indice"     : indice,
            "fecha_foto" : fecha,
            "altitud"    : altitud,
            "velocidad"  : velocidad,
            "residencia" : residencia,
        }

