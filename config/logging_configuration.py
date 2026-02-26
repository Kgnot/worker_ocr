import logging


class LoggingConfiguration:

    @staticmethod
    def configure(log_level: int) -> None:
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        )
