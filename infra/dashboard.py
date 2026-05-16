import os
import pandas as pd
from datetime import datetime
import sys

def get_terminal_size():
    import shutil
    return shutil.get_terminal_size((80, 20))

def print_header(title):
    width, _ = get_terminal_size()
    print("\n" + "=" * width)
    print(f"{title.center(width)}")
    print("=" * width)

def load_finance_summary():
    ledger_path = "enterprise/finance/ledger.csv"
    if not os.path.exists(ledger_path): return "N/A"
    df = pd.read_csv(ledger_path)
    if df.empty: return "Empty Ledger"
    total_trades = len(df)
    last_trade = df.iloc[-1]['timestamp']
    return f"Trades: {total_trades} | Last Action: {last_trade}"

def load_signals():
    sig_path = "enterprise/trading/ops_signals.csv"
    if not os.path.exists(sig_path): return []
    df = pd.read_csv(sig_path)
    return df.to_dict('records')

def run_dashboard():
    import time
    try:
        while True:
            os.system('cls' if os.name == 'nt' else 'clear')
            print_header("🚀 QUANT ENTERPRISE GLOBAL COMMAND CENTER")
            
            # 1. 公司状态
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"| Current Time: {now} | Status: OPERATING (AUTO-REFRESHING) |")
            
            # 2. 财务摘要
            print_header("🏛️ FINANCIAL SUMMARY")
            print(load_finance_summary())
            
            # 3. 市场雷达 (A股 + 美股信号)
            print_header("📡 MARKET RADAR (SIGNALS)")
            signals = load_signals()
            if not signals:
                print("NO ACTIVE BUY SIGNALS DETECTED.")
            else:
                print(f"{'TYPE':<10} | {'SYMBOL':<10} | {'NAME':<15}")
                print("-" * 40)
                for s in signals:
                    print(f"{s['type']:<10} | {s['code']:<10} | {s['name']:<15}")
                    
            # 4. 部门连线状态
            print_header("🔌 DEPARTMENT STATUS")
            departments = ["DATA", "RESEARCH", "TRADING", "FINANCE", "INFRA", "LEGAL"]
            status_line = " | ".join([f"{d}: OK" for d in departments])
            print(status_line)
            
            print("\n" + "=" * get_terminal_size()[0])
            print(f"Last updated: {now}. Next update in 60s. Press Ctrl+C to exit.")
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n\n👋 Dashboard closed. Returning to terminal.")

if __name__ == "__main__":
    run_dashboard()
