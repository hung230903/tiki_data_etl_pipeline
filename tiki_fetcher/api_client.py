import asyncio
import time
import aiohttp
import pandas as pd
from tiki_fetcher.config.crawler import URL, HEADERS
import os
from tiki_fetcher.config.logger import LOG_DIR
from tiki_fetcher.processing.transform import clean_description
from tiki_fetcher.utils.file_handler import (
    save_error_data_to_files, save_exception_data_to_files, save_success_data_to_files)
from tiki_fetcher.utils.time_handler import format_duration


async def get_product_info(session, semaphore, product_id, logger):
    retries = 3
    url = URL.format(product_id)
    status = None

    for retry in range(1, retries + 1):
        try:
            async with semaphore:
                async with session.get(url, headers=HEADERS) as response:
                    if response.status == 200:
                        data = await response.json()

                        images = data.get('images', [])
                        image_urls = [
                            img.get('base_url') or img.get('large_url')
                            for img in images
                            if isinstance(img, dict)
                        ]

                        product_info = {
                            'id': data['id'],
                            'name': data['name'],
                            'url_key': data['url_key'],
                            'price': data['price'],
                            'description': clean_description(data.get('description', '')),
                            'images': image_urls
                        }

                        logger.info(f'SUCCESS | ID: {product_id}')
                        return 'success', product_info
                    else:
                        status = response.status

                        if status >= 500 or status == 429:
                            logger.warning(f'ERROR | STATUS: {status} | ID: {product_id} | RETRIES: {retry}')
                            await asyncio.sleep(0.5 * retry)

        except Exception as e:
            status = type(e).__name__
            logger.error(f'EXCEPTION | {status} | ID: {product_id} | RETRIES: {retry}')
            await asyncio.sleep(0.5 * retry)

    return status, product_id


async def fetch_data(batch, logger):
    start_time = time.perf_counter()
    product_ids = get_product_ids()
    success_products = []
    success_cnt = 0
    error_cnt = 0
    exception_cnt = 0
    file_idx = 1

    os.makedirs(LOG_DIR, exist_ok=True)
    logger.info(f'JOB START | FETCHING {len(product_ids)} products')

    semaphore = asyncio.Semaphore(20)
    connector = aiohttp.TCPConnector(limit_per_host=20)
    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        for i in range(0, len(product_ids), batch):
            batch_ids = product_ids[i:i + batch]
            tasks = [get_product_info(session, semaphore, product_id, logger) for product_id in batch_ids]

            for task in asyncio.as_completed(tasks):
                status, product = await task

                if status == 'success':
                    success_products.append(product)
                    success_cnt += 1
                    if len(success_products) >= batch:
                        save_success_data_to_files(file_idx, success_products, logger)
                        success_products.clear()
                        file_idx += 1
                elif isinstance(status, int):
                    save_error_data_to_files(status, product, logger)
                    error_cnt += 1
                else:
                    save_exception_data_to_files(status, product, logger)
                    exception_cnt += 1

            if success_products:
                save_success_data_to_files(file_idx, success_products, logger)

    success_cnt += len(success_products)
    total_time = time.perf_counter() - start_time
    total_time_formatted = format_duration(total_time)
    logger.info(f"JOB END | SUCCESS: {success_cnt} products | ERROR: {error_cnt} products "
                f"| EXCEPTION: {exception_cnt} products | TOTAL TIME: {total_time_formatted}")


def get_product_ids():
    df = pd.read_csv('./products-0-200000(in).csv')
    product_ids = df.iloc[:, 0].tolist()
    return product_ids
