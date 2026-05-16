import akshare as ak
import pandas as pd
import os
from datetime import datetime, timedelta
import sys
import time

# 彻底禁用环境代理
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''
os.environ['no_proxy'] = '*'

def check_trend_signal(df):
    """趋势模型逻辑"""
    if len(df) < 200: return False
    df['sma10'] = df['收盘'].rolling(10).mean()
    df['sma30'] = df['收盘'].rolling(30).mean()
    df['sma200'] = df['收盘'].rolling(200).mean()
    df['vol_sma5'] = df['成交量'].rolling(5).mean()
    
    curr = df.iloc[-1]
    prev = df.iloc[-2]
    
    is_gold_cross = prev['sma10'] <= prev['sma30'] and curr['sma10'] > curr['sma30']
    is_bullish = curr['收盘'] > curr['sma200']
    is_vol_confirmed = curr['成交量'] > curr['vol_sma5'] * 1.2
    return is_gold_cross and is_bullish and is_vol_confirmed

def check_rebound_signal(df):
    """超跌反弹逻辑"""
    if len(df) < 30: return False
    # 简易 RSI 计算
    delta = df['收盘'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))
    
    curr = df.iloc[-1]
    prev = df.iloc[-2]
    
    is_oversold = curr['rsi'] < 30
    is_reversal = curr['收盘'] > df['最高'].iloc[-2] # 突破昨日高点
    return is_oversold and is_reversal

def run_ops_scan(limit=100):
    stock_list_path = "enterprise/data/raw/stock_list.csv"
    if not os.path.exists(stock_list_path):
        print("错误: 缺少股票列表")
        return
        
    stocks = pd.read_csv(stock_list_path)
    print(f"--- [COO 运营扫描] 正在检查前 {limit} 只股票 ---")
    
    results = []
    today = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=400)).strftime("%Y%m%d")

    for index, row in stocks.head(limit).iterrows():
        code = row['code']
        name = row['name']
        try:
            df = ak.stock_zh_a_hist(symbol=code, period="daily", start_date=start_date, end_date=today, adjust="qfq")
            if df.empty: continue
            
            if check_trend_signal(df.copy()):
                print(f"⭐ [趋势买点] {code} {name}")
                results.append({'code': code, 'name': name, 'type': 'TREND'})
            
            if check_rebound_signal(df.copy()):
                print(f"🌊 [超跌买点] {code} {name}")
                results.append({'code': code, 'name': name, 'type': 'REBOUND'})
                
        except:
            continue
            
    print(f"扫描完成。发现信号: {len(results)}")
    if results:
        pd.DataFrame(results).to_csv("enterprise/trading/ops_signals.csv", index=False, encoding="utf-8-sig")

if __name__ == "__main__":
    run_ops_scan(150) # COO 模式下增加扫描深度
