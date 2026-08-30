from web.app import create_app
from core.auth import authenticate
from utils.logger import get_logger
from db.repository import get_user

def app_factory():
    logger = get_logger()
    return create_app()
