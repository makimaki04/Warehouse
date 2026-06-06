import logging


def setup_logging(log_level: str) -> None:
    """Configure application logging."""

    logging.basicConfig(
        level=log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
