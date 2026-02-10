import json
import os
from tiki_fetcher.config.crawler import SUCCESS_DATA, ERROR_DATA

def save_success_data_to_files(file_idx, success_products, logger):
    os.makedirs(SUCCESS_DATA, exist_ok=True)
    with open(f'{SUCCESS_DATA}/products_{file_idx}.json', 'w', encoding='utf-8') as file:
        json.dump(success_products, file, ensure_ascii=False, indent=4)
    logger.info(f'SUCCESS | SAVED BATCH | TOTAL: {len(success_products)} | FILE: products_{file_idx}.json')

def save_error_data_to_files(status, pid, logger):
    os.makedirs(ERROR_DATA, exist_ok=True)
    with open(f'{ERROR_DATA}/{status}.txt', 'a') as file:
        file.write(f'{pid}\n')
    logger.error(f'FAILED | {status} | ID: {pid}')

def save_exception_data_to_files(status, pid, logger):
    os.makedirs(ERROR_DATA, exist_ok=True)
    with open(f'{ERROR_DATA}/{status}.txt', 'a') as file:
        file.write(f'{pid}\n')
    logger.error(f'FAILED | EXCEPTION | {status} | ID: {pid}')
