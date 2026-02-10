import json
import os
from psycopg2.extras import execute_batch

from tiki_fetcher.database.db_handler import create_database, create_table, connect_db
from tiki_fetcher.config.crawler import SUCCESS_DATA, BATCH_SIZE


def load_products_from_success_dir(logger):
    products = []
    total_files = 0

    if not os.path.exists(SUCCESS_DATA):
        logger.error(f"SUCCESS DIR NOT FOUND: {SUCCESS_DATA}")
        return products

    for filename in sorted(os.listdir(SUCCESS_DATA)):
        if not filename.endswith(".json"):
            continue

        file_path = os.path.join(SUCCESS_DATA, filename)

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if isinstance(data, list):
                products.extend(data)
                total_files += 1
            else:
                logger.warning(f"INVALID JSON FORMAT: {filename}")

        except Exception as e:
            logger.error(f"FAILED TO READ {filename}: {e}")

    logger.info(f"LOADED {len(products)} PRODUCTS FROM {total_files} FILES")
    return products


def save_products_to_db(products, logger):
    if not products:
        return

    query = """
            INSERT INTO products (id,
                                  name,
                                  url_key,
                                  price,
                                  description,
                                  images)
            VALUES (%s, %s, %s, %s, %s, %s::jsonb) ON CONFLICT (id) DO
            UPDATE SET
                name = EXCLUDED.name,
                url_key = EXCLUDED.url_key,
                price = EXCLUDED.price,
                description = EXCLUDED.description,
                images = EXCLUDED.images; \
            """

    values = [
        (
            p.get("id"),
            p.get("name"),
            p.get("url_key"),
            p.get("price"),
            p.get("description"),
            json.dumps(p.get("images", [])),
        )
        for p in products
        if p.get("id") is not None
    ]

    conn = connect_db()
    cursor = conn.cursor()

    try:
        execute_batch(cursor, query, values, page_size=100)
        conn.commit()

        logger.info(f"DB INSERTED/UPDATED {len(values)} PRODUCTS")

    except Exception as e:
        conn.rollback()
        logger.error(f"DB ERROR: {e}")
        raise

    finally:
        cursor.close()
        conn.close()


def load_data_to_db(logger):
    create_database(logger)
    create_table(logger)

    products = load_products_from_success_dir(logger)
    total = len(products)

    if total == 0:
        logger.warning("NO PRODUCTS FOUND")
        return

    for i in range(0, total, BATCH_SIZE):
        batch = products[i:i + BATCH_SIZE]
        save_products_to_db(batch, logger)

        logger.info(
            f"PROGRESS: {min(i + BATCH_SIZE, total)}/{total} PRODUCTS"
        )

    logger.info("JOB DONE - ALL PRODUCTS LOADED")
