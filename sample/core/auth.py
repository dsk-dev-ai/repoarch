from utils.helpers import sanitize


def authenticate(token):
    return sanitize(token) is not None
