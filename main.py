import asyncio

from tiki_fetcher.api_client import fetch_data
from tiki_fetcher.config.logger import setup_logger
from tiki_fetcher.config.crawler import BATCH_SIZE
from loads.load_data_to_postgres import load_data_to_db

if __name__ == '__main__':
    crawler_logger = setup_logger('fetcher', 'fetcher', 'fetcher.log')
    db_logger = setup_logger("db_handler", log_folder="db", log_file="db.log")

    asyncio.run(fetch_data(BATCH_SIZE, crawler_logger))
    load_data_to_db(db_logger)

