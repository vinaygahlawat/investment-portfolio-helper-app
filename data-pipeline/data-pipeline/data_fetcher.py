import requests
from datetime import datetime, timezone
from . import config

def fetch_data_from_yhfinanceapi(tickers: str, range: str) -> dict:
    
    querystring = {
        "symbols": tickers,
        "interval": "1d",
        "range": range
    }
    headers = {
        'X-API-KEY': config.YH_FINANCE_API_KEY
    }

    response = requests.request("GET", config.YH_PRICE_API, headers=headers, params=querystring)
    resp = response.json()
    return resp
