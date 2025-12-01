
import requests
import json
import os
import pandas as pd

CACHE_FILE="crypto_cache.json"

def download_full_crypto_list():
    url="https://api.coingecko.com/api/v3/coins/list"
    data=requests.get(url).json()
    with open(CACHE_FILE,"w") as f:
        json.dump(data,f)
    return data

def load_crypto_list():
    if not os.path.exists(CACHE_FILE):
        return download_full_crypto_list()
    with open(CACHE_FILE,"r") as f:
        return json.load(f)

crypto_list = load_crypto_list()

def find_crypto(query):
    q=query.lower()
    results=[]
    for c in crypto_list:
        if c["symbol"].lower()==q:
            results.append(c)
        elif q in c["id"].lower():
            results.append(c)
        elif q in c["name"].lower():
            results.append(c)
    return results

def fetch_data(symbol):
    symbol=symbol.lower()
    matches=find_crypto(symbol)
    if len(matches)==0:
        return None

    # 1️⃣ match perfetto con ID
    chosen=None
    for coin in matches:
        if coin["id"].lower()==symbol:
            chosen=coin
            break

    # 2️⃣ match perfetto con ticker
    if chosen is None:
        for coin in matches:
            if coin["symbol"].lower()==symbol:
                chosen=coin
                break

    # 3️⃣ match che inizia con la query
    if chosen is None:
        prefix=[c for c in matches if c["id"].startswith(symbol)]
        if len(prefix)==1:
            chosen=prefix[0]
        elif len(prefix)>1:
            return prefix

    # 4️⃣ ancora più risultati → fai scegliere
    if chosen is None:
        if len(matches)>1:
            return matches
        chosen=matches[0]

    coin_id=chosen["id"]
    url=f"https://api.coingecko.com/api/v3/coins/{coin_id}"
    info=requests.get(url).json()
    if "market_data" not in info:
        return None

    chart=requests.get(
        f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart?vs_currency=usd&days=30"
    ).json()
    if "prices" not in chart:
        return None

    df=pd.DataFrame(chart["prices"],columns=["time","price"])
    info["prices_df"]=df
    return info
