from config import load_config

def connect(cfg):
    return {"dsn": cfg.get("db")}
