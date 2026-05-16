import akshare as ak
import pandas as pd
import os
from datetime import datetime
import requests
import time

# 彻底禁用环境代理
os.environ['HTTP_PROXY'] = ''
os.environ['HTTPS_PROXY'] = ''
os.environ['http_proxy'] = ''
os.environ['https_proxy'] = ''
os.environ['no_proxy'] = '*'

def fetch_stock_list(retries=3):
    """获取所有A股股票列表 (带重试逻辑)"""
    for i in range(retries):
        try:
            print(f"正在获取A股股票列表 (尝试 {i+1}/{retries})...")
            stock_info_a_code_name_df = ak.stock_info_a_code_name()
            return stock_info_a_code_name_df
        except Exception as e:
            print(f"尝试失败: {e}")
            time.sleep(2)
    return pd.DataFrame()

def fetch_daily_data(symbol, start_date, end_date, retries=3):
    """获取指定股票的历史日线数据 (带重试逻辑)"""
    for i in range(retries):
        try:
            # print(f"正在获取股票 {symbol} 的日线数据 (尝试 {i+1}/{retries})...")
            stock_zh_a_hist_df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
            return stock_zh_a_hist_df
        except Exception as e:
            time.sleep(1)
    return pd.DataFrame()

if __name__ == "__main__":
    # 创建数据存储目录
    data_dir = os.path.join(os.path.dirname(__file__), "raw")
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"创建数据目录: {data_dir}")

    # 1. 获取股票列表并保存
    stocks = fetch_stock_list()
    stocks.to_csv(os.path.join(data_dir, "stock_list.csv"), index=False, encoding="utf-8-sig")
    print(f"股票列表已保存，共计 {len(stocks)} 只股票。")

    # 2. 示例：获取上证指数 (sh000001) 的数据（或任意一只股票）
    # 注意：akshare 的 stock_zh_a_hist 接收的是 6 位代码，如 000001
    sample_code = "000001" 
    today = datetime.now().strftime("%Y%m%d")
    sample_data = fetch_daily_data(sample_code, start_date="20200101", end_date=today)
    
    if not sample_data.empty:
        file_path = os.path.join(data_dir, f"{sample_code}_daily.csv")
        sample_data.to_csv(file_path, index=False, encoding="utf-8-sig")
        print(f"示例数据 ({sample_code}) 已保存至: {file_path}")
