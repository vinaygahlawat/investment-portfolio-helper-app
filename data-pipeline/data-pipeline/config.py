import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# --- DATABASE CONFIGURATION ---
# Resolves the database path relative to the project root.
# Assumes 'data-pipeline' and 'server' are sibling directories.
# TODO Need to modify this when database is migrated and monorepo is refactored to polyrepo
DATABASE_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'server', 'data', 'dev.db'))

TARGET_TICKERS = "NVDA,GOOG,AAPL,MSFT"

# --- API Keys and Sensitive Data ---
# os.environ.get() safely retrieves variable or returns None if not set.
YH_FINANCE_API_KEY = os.environ.get("YH_FINANCE_API_KEY")
YH_BASE_API = "https://yfapi.net"
YH_PRICE_API = YH_BASE_API + "/v8/finance/spark"
