import psycopg2

from tiki_fetcher.config.database import DB_CONFIG

DB_NAME = "tiki_fetcher"


def create_database(logger):
    sys_conn = psycopg2.connect(
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database="postgres",
        connect_timeout=10,
    )
    sys_conn.autocommit = True
    cursor = sys_conn.cursor()

    cursor.execute(
        "SELECT 1 FROM pg_database WHERE datname = %s",
        (DB_NAME,)
    )

    exists = cursor.fetchone()

    if not exists:
        cursor.execute(f'CREATE DATABASE "{DB_NAME}"')
        logger.info(f"DATABASE CREATED: {DB_NAME}")
    else:
        logger.info(f"DATABASE EXISTS: {DB_NAME}")

    cursor.close()
    sys_conn.close()


def connect_db():
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_NAME,
        connect_timeout=10,
        keepalives=1,
        keepalives_idle=30,
    )


def create_table(logger):
    try:
        with open("./sql/schema.sql", "r", encoding="utf-8") as f:
            query = f.read()

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(query)
        conn.commit()

        cursor.close()
        conn.close()

        logger.info("TABLE CREATED / EXISTS")

    except Exception as e:
        logger.error(f"TABLE CREATE ERROR: {e}")
        raise
