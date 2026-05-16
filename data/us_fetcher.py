import akshare as ak
import pandas as pd
import os
from datetime import datetime
import time

# 禁用环境代理
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''

def fetch_us_stock_list(retries=3):
    """获取美股股票列表 (纳斯达克/纽交所等)"""
    for i in range(retries):
        try:
            print(f"正在获取美股列表 (尝试 {i+1}/{retries})...")
            # 使用 akshare 的 get_us_stock_name 获取美股代码和名称
            us_stocks = ak.get_us_stock_name()
            return us_stocks
        except Exception as e:
            print(f"尝试失败: {e}")
            time.sleep(2)
    return pd.DataFrame()

def fetch_us_daily_data(symbol, start_date, end_date, retries=3):
    """获取指定美股的历史日线数据"""
    for i in range(retries):
        try:
            # 美股接口：stock_us_hist
            df = ak.stock_us_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
            return df
        except Exception as e:
            time.sleep(1)
    return pd.DataFrame()

if __name__ == "__main__":
    data_dir = "enterprise/data/raw"
    if not os.path.exists(data_dir): os.makedirs(data_dir)
    
    # 1. 获取并保存美股清单
    us_stocks = fetch_us_stock_list()
    if not us_stocks.empty:
        us_stocks.to_csv(os.path.join(data_dir, "us_stock_list.csv"), index=False, encoding="utf-8-sig")
        print(f"美股列表已保存，共计 {len(us_stocks)} 只股票。")
    
    # 2. 示例：获取 NVDA (英伟达) 数据
    sample_code = "105.NVDA" # AkShare 美股格式通常是 105.代码
    today = datetime.now().strftime("%Y%m%d")
    sample_data = fetch_us_daily_data(sample_code, start_date="20230101", end_date=today)
    if not sample_data.empty:
        sample_data.to_csv(os.path.join(data_dir, "NVDA_daily.csv"), index=False, encoding="utf-8-sig")
        print(f"示例数据 (NVDA) 已保存。")
