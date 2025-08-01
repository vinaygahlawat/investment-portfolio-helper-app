import sqlite3
from datetime import datetime, timezone
from . import config

def connect_db(db_path):
    """Establish a connection to the db"""
    print(f"\t\tEstablishing DB connection, path is {db_path} ...")
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;") # for foreign key support
    return conn


def get_all_stock_tickers(conn):
    """
    Retrieve all stock tickers currently being tracked.
    """
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT ticker
        FROM Stock
        """
    )
    result = []
    for row in cursor:
        result.append(str(row[0]))
    if result:
        return ",".join(result)
    else:
        raise sqlite3.Error(f"Could not retrieve stock tickers from Stock table.")


def get_stock_id_by_ticker(conn, ticker: str) -> int:
    """
    Retrieve the ID, current step value, and current step value price of an existing stock by its ticker.
    Raises a ValueError if the ticker is not found.
    """
    print(f"\t\tStarting function to fetch stock ID for {ticker} ...")
    cursor = conn.cursor()
    cursor.execute("SELECT id, currentStep, stepPrice FROM Stock WHERE ticker = ?", (ticker.upper(),))
    result = cursor.fetchone()
    if result:
        return result
    else:
        raise ValueError(f"Stock with ticker '{ticker}' not found in the database.")


def update_stock_current_step_data(conn, ticker: str, current_step: int, current_step_price: float):
    print(f"\t\tBeginning update for {ticker} with step value of {current_step} and step value price of {current_step_price}...")
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE Stock
            SET currentStep = ?,
            stepPrice = ?
            WHERE ticker = ?
            """,
            (current_step, current_step_price, ticker)
        )
    except ValueError as e:
        print(f"[DB Error] ValueError: {e}")
        raise
    except sqlite3.Error as e:
        print(f"[DB Error] Database error during upsert for {ticker}: {e}")
        raise
    except Exception as e:
        print(f"[DB Error] An unexpected error occurred: {e}")
        raise


def upsert_stock_step_data(conn, ticker: str, time_in_seconds: float, step_value: int):
    """
    Upserts a single step data point for a given stock ticker identified by its ticker.
    Assumes the stock already exists in the database.
    Updates the step data if it exists for the given date, otherwise inserts it.

    Args:
        ticker (str): The stock ticker symbol (e.g. 'NVDA').
        timestamp (datetime): The date/time for the step, as a Python datetime object.
        step_value (int): The step value for this stock on this date.
    """
    print(f"\t\tBeginning upsert for {ticker} with step value of {step_value} ...")
    try:
        cursor = conn.cursor()

        stock_id, current_step, current_step_price = get_stock_id_by_ticker(conn, ticker)

        # date_for_db = timestamp.strftime('%Y-%m-%d')
        utc_timestamp = datetime.fromtimestamp(time_in_seconds, tz=timezone.utc)
        # if timestamp.tzinfo is None:
        #     utc_timestamp = timestamp.replace(tzinfo=timezone.utc)
        # else:
        #     utc_timestamp = timestamp.astimezone(timezone.utc)

        date_for_db = int(utc_timestamp.timestamp() * 1000)
        print(f"\t\t[DB] Date timestamp is {date_for_db}")

        cursor.execute(
            """
            UPDATE StepData
            SET stepValue = ?
            WHERE stockId = ? AND date = ?
            """,
            (step_value, stock_id, date_for_db)
        )

        if cursor.rowcount == 0:
            # If no row was updated, it means the record does not exist.
            print(f"\t\t[DB] Inserting new step data for {ticker} on {date_for_db}...")
            cursor.execute(
                """
                INSERT INTO StepData (date, stepValue, stockId)
                VALUES (?, ?, ?)
                """,
                (date_for_db, step_value, stock_id)
            )
        else:
            print(f"\t\t[DB] Updated step data for {ticker} on {date_for_db}.")
    except ValueError as e:
        print(f"[DB Error] ValueError: {e}")
        raise
    except sqlite3.Error as e:
        print(f"[DB Error] Database error during upsert for {ticker}: {e}")
        raise
    except Exception as e:
        print(f"[DB Error] An unexpected error occurred: {e}")
        raise
