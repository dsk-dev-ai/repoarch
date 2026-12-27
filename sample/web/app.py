from utils.logger import get_logger
from web.app import create_app


def app_factory():
    logger = get_logger()
    return create_app()
