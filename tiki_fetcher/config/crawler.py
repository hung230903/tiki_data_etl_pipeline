import os
from dotenv import load_dotenv
import json

load_dotenv()

BATCH_SIZE = 500

URL = os.getenv('URL')
HEADERS = json.loads(os.getenv('HEADERS'))

DATA_DIR = './data'
SUCCESS_DATA = os.path.join(DATA_DIR, 'success')
ERROR_DATA = os.path.join(DATA_DIR, 'error')
