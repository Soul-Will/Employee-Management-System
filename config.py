import os 
from dotenv import load_dotenv

load_dotenv()

DB_URL = os.environ.get("DB_URL")
SENDER_MAIL = os.environ.get("SENDER_MAIL")
PASSWORD = os.environ.get("PASSWORD")
SEC_KEY = os.environ.get("SEC_KEY")
ALGO = os.environ.get("ALGO")
