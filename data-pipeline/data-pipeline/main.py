import schedule
import time
from datetime import datetime, timezone
from .data_fetcher import fetch_data_from_yhfinanceapi
from .db_utils import connect_db, get_stock_id_by_ticker, upsert_stock_step_data, update_stock_current_step_data, get_all_stock_tickers
from .data_processor import calculate_new_step_value
from . import config

def run_data_pipeline():
    """
    Orchestrates the entire ELT pipeline
    """
    print(f"\n--- Running Data Pipeline at {datetime.now(timezone.utc)}")
    db_conn = None
    try:
        # TODO Dynamically calculate what the range of time to pass to YH Finance
        db_conn = connect_db(config.DATABASE_FILE)
        db_conn.isolation_level = None # manage transactions manually - turn off autocommit

        target_tickers = get_all_stock_tickers(db_conn)

        price_data = fetch_data_from_yhfinanceapi(target_tickers, "2d")

        for ticker in price_data.keys():
            print(f"Processing ticker: {ticker}...")

            try:
                # if ticker != "NVDA":
                #     continue
                timestamps: list[str] = price_data[ticker].get('timestamp')
                closing_prices: list[str] = price_data[ticker].get('close')
                if timestamps and closing_prices and len(timestamps) == len(closing_prices):
                    for timestamp, close_price in zip(timestamps, closing_prices):
                        print(f"\ttimestamp:close is {timestamp}:{close_price}")
                        stock_id, current_step, current_step_price = get_stock_id_by_ticker(db_conn, ticker)
                        print(f"\t[DB] StockID|Step|Price: {stock_id}|{current_step}|{current_step_price}")
                        updated_step, updated_step_price = calculate_new_step_value(current_step, current_step_price, close_price)
                        print(f"\tUpdated step and price for {stock_id} is: {updated_step}|{updated_step_price}")
                        upsert_stock_step_data(db_conn, ticker, timestamp, updated_step)
                        update_stock_current_step_data(db_conn, ticker, updated_step, updated_step_price)
                db_conn.commit()
                print(f"\t[DB] Successfully upserted step data for {ticker} - {timestamp}: {updated_step}")
            except Exception as e:
                if db_conn:
                    db_conn.rollback()
                print(f"[Pipeline Error] Failed to process or save data from {ticker}, ROLLING BACK changes. {e}")
                continue

    except Exception as e:
        print(f"[Pipeline Error] An unrecoverable error occurred during pipeline execution: {e}.")
    finally:
        if db_conn:
            db_conn.close()
            print("Database connection closed.")


if __name__ == '__main__':
    print('Starting data pipeline scheduler...')

    run_data_pipeline()

    # schedule.every().day.at("18:00").do(run_data_pipeline)
    # print("Scheduler is configured to run every day at 18:00. To stop, press Ctrl+C")

    # while True:
    #     schedule.run_pending()
    #     time.sleep(1)
