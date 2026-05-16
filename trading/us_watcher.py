import akshare as ak
import pandas as pd
import os
from datetime import datetime, timedelta
import time

# 彻底禁用环境代理
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''
os.environ['no_proxy'] = '*'

# 核心监控名单 (Mag 7 + 半导体巨头)
WATCH_LIST = {
    "105.NVDA": "Nvidia",
    "105.AAPL": "Apple",
    "105.MSFT": "Microsoft",
    "105.GOOGL": "Alphabet",
    "105.AMZN": "Amazon",
    "105.META": "Meta",
    "105.TSLA": "Tesla",
    "105.TSM": "TSMC",
    "105.ASML": "ASML"
}

def check_us_trend(symbol):
    try:
        today = datetime.now().strftime("%Y%m%d")
        start_date = (datetime.now() - timedelta(days=400)).strftime("%Y%m%d")
        df = ak.stock_us_hist(symbol=symbol, period="daily", start_date=start_date, end_date=today, adjust="qfq")
        if df.empty or len(df) < 200: return None
        
        # 简单均线策略逻辑
        df['sma10'] = df['收盘'].rolling(10).mean()
        df['sma30'] = df['收盘'].rolling(30).mean()
        df['sma200'] = df['收盘'].rolling(200).mean()
        
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 信号：金叉 + 价格在200日线上
        if prev['sma10'] <= prev['sma30'] and curr['sma10'] > curr['sma30'] and curr['收盘'] > curr['sma200']:
            return "BUY"
        return "HOLD"
    except:
        return None

def high_value_watcher():
    print(f"--- [美股巨头盯盘服务已启动] ---")
    while True:
        signals = []
        for code, name in WATCH_LIST.items():
            print(f"正在检查: {name} ({code})...")
            res = check_us_trend(code)
            if res == "BUY":
                print(f"🔥 [美股信号] {name} 触发买入条件！")
                signals.append({'code': code, 'name': name, 'type': 'US_TECH', 'time': datetime.now().strftime("%H:%M:%S")})
            time.sleep(2) # 避免频率过高被封
            
        if signals:
            # 更新到信号文件供看板读取
            df_sig = pd.DataFrame(signals)
            df_sig.to_csv("enterprise/trading/ops_signals.csv", mode='a', header=False, index=False, encoding="utf-8-sig")
            
        print(f"轮询结束。等待下一次巡检...")
        time.sleep(3600) # 每小时巡检一次

if __name__ == "__main__":
    high_value_watcher()
