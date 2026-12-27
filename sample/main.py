from config import load_config
from db.connection import connect
from web.app import create_app


def main():
    cfg = load_config()
    conn = connect(cfg)
    app = create_app(conn)
    app.run()


if __name__ == "__main__":
    main()
