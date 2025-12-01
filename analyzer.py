
import numpy as np

def compute_rsi(prices, period=14):
    delta=prices.diff()
    gain=(delta.where(delta>0,0)).rolling(period).mean()
    loss=(-delta.where(delta<0,0)).rolling(period).mean()
    rs=gain/loss
    rsi=100-(100/(1+rs))
    return rsi.iloc[-1]

def analyze_crypto(data):
    price=data["market_data"]["current_price"]["usd"]
    df=data["prices_df"]
    rsi=compute_rsi(df["price"])
    trend="📈 Uptrend" if df["price"].iloc[-1]>df["price"].iloc[0] else "📉 Downtrend"

    if rsi<30: zone="🟢 *BUY ZONE*"
    elif rsi>70: zone="🔴 *SELL ZONE*"
    else: zone="🟡 *NEUTRO*"

    return f"""
*📊 Analisi Crypto*

💰 Prezzo: *${price}*
📈 Trend: {trend}
📉 RSI: *{rsi:.2f}*

📌 Valutazione: {zone}
"""
