import akshare as ak
import pandas as pd
import os
from datetime import datetime, timedelta
import sys

# 导入我们的策略逻辑 (简化版用于扫描)
def check_signal(symbol):
    try:
        today = datetime.now().strftime("%Y%m%d")
        start_date = (datetime.now() - timedelta(days=400)).strftime("%Y%m%d")
        
        # 获取行情
        df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=today, adjust="qfq")
        if df.empty or len(df) < 200:
            return None
            
        # 计算指标
        df['sma10'] = df['收盘'].rolling(10).mean()
        df['sma30'] = df['收盘'].rolling(30).mean()
        df['sma200'] = df['收盘'].rolling(200).mean()
        df['vol_sma5'] = df['成交量'].rolling(5).mean()
        
        # 最新一行
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        
        # 信号逻辑
        # 1. 均线金叉 (10日上穿30日)
        is_gold_cross = prev['sma10'] <= prev['sma30'] and curr['sma10'] > curr['sma30']
        # 2. 趋势过滤 (价格 > 200日线)
        is_bullish = curr['收盘'] > curr['sma200']
        # 3. 成交量确认 (放量)
        is_vol_confirmed = curr['成交量'] > curr['vol_sma5'] * 1.2
        
        if is_gold_cross and is_bullish and is_vol_confirmed:
            return "BUY"
        return "HOLD"
    except Exception as e:
        return None

if __name__ == "__main__":
    stock_list_path = "enterprise/data/raw/stock_list.csv"
    if not os.path.exists(stock_list_path):
        print("请先运行 data/fetcher.py 获取股票列表")
        sys.exit()
        
    stocks = pd.read_csv(stock_list_path)
    print(f"开始全量扫描 A股 市场信号 (总计 {len(stocks)} 只股票)...")
    
    signals = []
    # 记录扫描进度
    total = len(stocks)
    for index, row in stocks.iterrows():
        code = row['code']
        name = row['name']
        
        # 每扫描 100 只打印一次进度
        if index % 100 == 0:
            print(f"进度: {index}/{total} ({(index/total)*100:.1f}%) ...")
            
        sig = check_signal(code)
        if sig == "BUY":
            print(f"\n🔥 [发现信号] 代码: {code} | 名称: {name}")
            signals.append({'code': code, 'name': name, 'scan_time': datetime.now().strftime("%Y-%m-%%d %H:%M:%S")})
            
    if not signals:
        print("\n扫描结束：当前全市场未发现符合多因子模型的买入信号。")
    else:
        print(f"\n✅ 扫描结束，全市场共发现 {len(signals)} 个潜在机会。")
        # 保存扫描结果到 finance 部门作为记录
        result_df = pd.DataFrame(signals)
        result_path = "enterprise/finance/signals_report.csv"
        result_df.to_csv(result_path, index=False, encoding="utf-8-sig")
        print(f"信号报告已存至: {result_path}")
