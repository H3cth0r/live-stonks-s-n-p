# (Keep all your imports and initial setup the same)
import os
import yfinance as yf
import plotly.graph_objects as go
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import pandas as pd
import ta
import json
import time
from threading import Thread
from datetime import datetime 
import numpy as np

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key!'
socketio = SocketIO(app, async_mode='eventlet') 
thread = None

def get_asset_data(ticker, period='1d', interval='1m'):
    """Fetches asset data from Yahoo Finance."""
    return yf.download(tickers=ticker, period=period, interval=interval)

def add_technical_indicators(df):
    """adds technical indicators to the DataFrame."""
    close_prices = df['Close'].squeeze()
    if not isinstance(close_prices, pd.Series):
        return df 
    df['SMA_20'] = ta.trend.sma_indicator(close_prices, window=20)
    df['RSI_14'] = ta.momentum.rsi(close_prices, window=14)
    bollinger = ta.volatility.BollingerBands(close=close_prices, window=20, window_dev=2)
    df['BB_high'] = bollinger.bollinger_hband()
    df['BB_low'] = bollinger.bollinger_lband()
    return df


def background_thread(ticker):
    """
    runs in the background and periodically fetches new data
    and emits it to the connected clients.
    """
    print("Background thread started.")
    while True:
        try:
            print(f"\n[{datetime.now()}] Fetching new data for {ticker}...")
            data = get_asset_data(ticker, period='1d', interval='1m')
            
            if data.empty:
                print(f"[{datetime.now()}] No data returned from yfinance.")
                socketio.sleep(60)
                continue
            
            latest_timestamp = data.index[-1]
            print(f"[{datetime.now()}] Data fetched. Latest timestamp: {latest_timestamp}")

            data = add_technical_indicators(data)

            data.replace([np.inf, -np.inf], np.nan, inplace=True)
            data = data.astype(object).where(pd.notnull(data), None)

            plot_data = {
                'x': data.index.strftime('%Y-%m-%d %H:%M:%S').tolist(),
                'open': data['Open'].squeeze().tolist(),
                'high': data['High'].squeeze().tolist(),
                'low': data['Low'].squeeze().tolist(),
                'close': data['Close'].squeeze().tolist(),
                'sma_20': data['SMA_20'].squeeze().tolist(),
                'bb_high': data['BB_high'].squeeze().tolist(),
                'bb_low': data['BB_low'].squeeze().tolist(),
            }
            
            print(f"[{datetime.now()}] Emitting 'update_data' event to clients.")
            socketio.emit('update_data', json.dumps(plot_data))
            
        except Exception as e:
            import traceback
            print(f"An error occurred in the background thread: {e}")
            traceback.print_exc()

        socketio.sleep(60)

@app.route('/')
def plot():
    global thread
    asset_type = os.environ.get('ASSET_TYPE', 'CRYPTO')

    if asset_type.upper() == 'CRYPTO':
        ticker = 'BTC-USD'
        title = 'Bitcoin (BTC-USD) Live Plot'
    else:
        ticker = 'AAPL'
        title = 'Apple Inc. (AAPL) Live Plot'
        print("WARNING: Stock data only updates during market hours.")

    if thread is None:
        thread = socketio.start_background_task(target=background_thread, ticker=ticker)

    data = get_asset_data(ticker)
    data = add_technical_indicators(data)

    fig = go.Figure()
    fig.add_trace(go.Candlestick(x=data.index,
                               open=data['Open'],
                               high=data['High'],
                               low=data['Low'],
                               close=data['Close'],
                               name='Market Data'))
    fig.add_trace(go.Scatter(x=data.index, y=data['SMA_20'], name='SMA 20', line=dict(color='blue', width=1)))
    fig.add_trace(go.Scatter(x=data.index, y=data['BB_high'], name='Bollinger High', line=dict(color='orange', width=1)))
    fig.add_trace(go.Scatter(x=data.index, y=data['BB_low'], name='Bollinger Low', line=dict(color='orange', width=1)))
    fig.update_layout(title=title, yaxis_title='Price (USD)', xaxis_rangeslider_visible=True)

    plot_div = fig.to_html(full_html=False)

    return render_template('index.html', plot_div=plot_div, asset_type=asset_type, plot_title=title)


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
