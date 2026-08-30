from db.repository import find_all
from core.cache import get_cached

class User:
    def __init__(self, name):
        self.name = name

class Order:
    def __init__(self, user, amount):
        self.user = user
        self.amount = amount
