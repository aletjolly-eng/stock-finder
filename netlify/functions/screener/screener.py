import yfinance as yf
import pandas as pd

def calculate_rsi(prices, window=14):
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(prices, fast=12, slow=26, signal=9):
    exp1 = prices.ewm(span=fast).mean()
    exp2 = prices.ewm(span=slow).mean()
    macd = exp1 - exp2
    signal_line = macd.ewm(span=signal).mean()
    return macd, signal_line

def screen_stocks(symbols):
    results = []
    for symbol in symbols:
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period="1mo")
            if len(hist) < 20:
                continue

            current_price = hist['Close'].iloc[-1]
            volume_avg = hist['Volume'].mean()
            beta = stock.info.get('beta', 0)

            price_5d_ago = hist['Close'].iloc[-6]
            perf_5d = (current_price - price_5d_ago) / price_5d_ago

            rsi = calculate_rsi(hist['Close']).iloc[-1]
            macd, signal = calculate_macd(hist['Close'])
            macd_bullish = (macd.iloc[-1] > signal.iloc[-1])

            if (100 <= current_price <= 5000 and
                volume_avg > 50000 and
                beta > 1.0 and
                perf_5d >= 0.03 and
                40 <= rsi <= 70 and
                macd_bullish):
                results.append({
                    'symbol': symbol,
                    'price': round(current_price, 2),
                    'perf_5d': round(perf_5d * 100, 2)
                })
        except Exception as e:
            print(f"Error with {symbol}: {e}")
    return sorted(results, key=lambda x: x['perf_5d'], reverse=True)[:10]

def handler(event, context):
nifty_50_symbols = [
        "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
        "HINDUNILVR.NS", "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "KOTAKBANK.NS",
        "BAJFINANCE.NS", "LT.NS", "HCLTECH.NS", "ASIANPAINT.NS", "AXISBANK.NS",
        "MARUTI.NS", "TITAN.NS", "SUNPHARMA.NS", "BAJAJFINSV.NS", "DMART.NS",
        "ULTRACEMCO.NS", "NTPC.NS", "ONGC.NS", "WIPRO.NS", "POWERGRID.NS",
        "ADANIPORTS.NS", "M&M.NS", "JSWSTEEL.NS", "HINDALCO.NS", "TATASTEEL.NS",
        "INDUSINDBK.NS", "GRASIM.NS", "TECHM.NS", "HDFCLIFE.NS", "DRREDDY.NS",
        "DIVISLAB.NS", "SBILIFE.NS", "BPCL.NS", "ADANIENT.NS", "TATAMOTORS.NS",
        "COALINDIA.NS", "HEROMOTOCO.NS", "CIPLA.NS", "EICHERMOT.NS", "APOLLOHOSP.NS",
        "BRITANNIA.NS", "UPL.NS", "NESTLEIND.NS", "LTIM.NS", "HINDZINC.NS"
    ]
    symbols = nifty_50_symbols

    top_stocks = screen_stocks(symbols)

    return {
        'statusCode': 200,
        'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
        'body': pd.DataFrame(top_stocks).to_json(orient='records')
    }

