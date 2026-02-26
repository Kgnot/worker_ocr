import logging
import os
from dataclasses import dataclass

"""
Configuración de la aplicación según el perfil.
"""
@dataclass(frozen=True)
class Settings:
    profile: str
    log_level: int

    @staticmethod
    def load() -> "Settings":
        profile = os.getenv("PROFILE", "DEV").upper()

        log_level = (
            logging.INFO if profile == "PROD"
            else logging.DEBUG
        )

        return Settings(
            profile=profile,
            log_level=log_level,
        )
