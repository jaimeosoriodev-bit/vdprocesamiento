import os
import psycopg2
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load .env (override=True para que los límites locales de VRAM prevalezcan sobre ~/.zshrc)
load_dotenv(override=True)

# Database Configuration
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT")
}
SCHEMA_NAME = os.getenv("SCHEMA_NAME")

# Initialize default variables to None or empty (values are populated from DB or .env)
CSV_FILE = None
TABLE_NAME_MAIN = None
TABLE_NAME_CLASES = None
AZURE_ACCOUNT_URL = None
CONTAINER_NAME = None
BLOB_NAME = None
OLLAMA_API_URL = os.getenv("OLLAMA_API_URL", "http://127.0.0.1:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
OLLAMA_NUM_PARALLEL = int(os.getenv("OLLAMA_NUM_PARALLEL", "2"))
OLLAMA_MAX_CONCURRENCY = int(os.getenv("OLLAMA_MAX_CONCURRENCY", str(OLLAMA_NUM_PARALLEL)))
OLLAMA_GPU_COOLDOWN_MS = int(os.getenv("OLLAMA_GPU_COOLDOWN_MS", "100"))
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "15m")
OLLAMA_KV_CACHE_TYPE = os.getenv("OLLAMA_KV_CACHE_TYPE", "q8_0")
OLLAMA_MAX_RSS_GB = float(os.getenv("OLLAMA_MAX_RSS_GB", "20.0"))
OLLAMA_PARALLEL_CLASSES = os.getenv("OLLAMA_PARALLEL_CLASSES", "false").strip().lower() in ("1", "true", "yes")
BATCH_SIZE = None
MAX_WORKERS = None
CHUNK_SIZE = None
PK_COL = None
OLLAMA_TIMEOUT = None
OLLAMA_TEMPERATURE = None
OLLAMA_HOST = None
MINIO_ENDPOINT = None
MINIO_BUCKET = None
MINIO_PATH = None

# Engine selector: OLLAMA or JEV
CLASSIFIER_ENGINE = os.getenv("CLASSIFICATION_ENGINE", os.getenv("CLASSIFIER_ENGINE", "OLLAMA")).strip().upper()

# TypeSafe Jev Configuration
JEV_TOKEN = os.getenv("JEV_TOKEN") or os.getenv("TYPESAFE_API_KEY")
TYPESAFE_API_KEY = JEV_TOKEN
JEV_MODEL = os.getenv("JEV_MODEL", "jev-latest")
TYPESAFE_API_URL = os.getenv("TYPESAFE_API_URL", "https://api.typesafe.ai/v1/systemone")
JEV_MAX_WORKERS = int(os.getenv("JEV_MAX_WORKERS", "20"))
JEV_BATCH_SIZE = int(os.getenv("JEV_BATCH_SIZE", "200"))

# Secrets directly from .env
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY")

def load_config_from_db():
    global CSV_FILE, TABLE_NAME_MAIN, TABLE_NAME_CLASES, AZURE_ACCOUNT_URL
    global CONTAINER_NAME, BLOB_NAME, OLLAMA_API_URL, OLLAMA_MODEL, BATCH_SIZE, MAX_WORKERS
    global PK_COL, OLLAMA_TIMEOUT, OLLAMA_TEMPERATURE, OLLAMA_HOST
    global MINIO_ENDPOINT, MINIO_BUCKET, MINIO_PATH
    global CHUNK_SIZE
    
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        with conn.cursor() as cur:
            cur.execute(f'SELECT config_key, config_value FROM "{SCHEMA_NAME}"."app_config"')
            rows = cur.fetchall()
            
            for key, val in rows:
                if key == "CSV_FILE": CSV_FILE = val
                elif key == "TABLE_NAME_MAIN": TABLE_NAME_MAIN = val
                elif key == "TABLE_NAME_CLASES": TABLE_NAME_CLASES = val
                elif key == "AZURE_ACCOUNT_URL": AZURE_ACCOUNT_URL = val
                elif key == "CONTAINER_NAME": CONTAINER_NAME = val
                elif key == "BLOB_NAME": BLOB_NAME = val
                elif key == "OLLAMA_API_URL": OLLAMA_API_URL = val
                elif key == "OLLAMA_MODEL": OLLAMA_MODEL = val
                elif key == "BATCH_SIZE": BATCH_SIZE = val
                elif key == "MAX_WORKERS": MAX_WORKERS = val
                elif key == "CHUNK_SIZE": CHUNK_SIZE = val
                elif key == "PK_COL": PK_COL = val
                elif key == "OLLAMA_TIMEOUT": OLLAMA_TIMEOUT = val
                elif key == "OLLAMA_TEMPERATURE": OLLAMA_TEMPERATURE = val
                elif key == "OLLAMA_HOST": OLLAMA_HOST = val
                elif key == "MINIO_ENDPOINT": MINIO_ENDPOINT = val
                elif key == "MINIO_BUCKET": MINIO_BUCKET = val
                elif key == "MINIO_PATH": MINIO_PATH = val
                
        conn.close()
    except Exception as e:
        logger.error(f"Failed to load config from database: {e}")

# Load configuration automatically upon import
load_config_from_db()
