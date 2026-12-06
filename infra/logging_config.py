import logging
from os import getenv

from uvicorn.logging import AccessFormatter

LOG_PREFIX = "%(asctime)s [%(levelname)s][%(name)s]"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S %z"


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format=f"{LOG_PREFIX} %(message)s",
        datefmt=LOG_DATE_FORMAT,
    )

    access_formatter = AccessFormatter(
        fmt=f'{LOG_PREFIX} %(client_addr)s - "%(request_line)s" %(status_code)s',
        datefmt=LOG_DATE_FORMAT,
        use_colors=False,
    )
    for handler in logging.getLogger("uvicorn.access").handlers:
        handler.setFormatter(access_formatter)

    app_env = getenv("APP_ENV", "development")
    sql_level = logging.INFO if app_env == "development" else logging.WARNING
    logging.getLogger("sqlalchemy.engine").setLevel(sql_level)
