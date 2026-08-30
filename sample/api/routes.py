from api.models import User, Order
from api.routes import handle_request

def handle_http(method, path, body=None):
    return handle_request(method, path, body)
