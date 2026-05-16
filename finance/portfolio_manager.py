import pandas as pd
import os
from datetime import datetime

class PortfolioManager:
    def __init__(self, base_path="enterprise/finance"):
        self.base_path = base_path
        self.ledger_path = os.path.join(base_path, "ledger.csv")
        self.portfolio_path = os.path.join(base_path, "portfolio_status.csv")
        
        # 初始化账本
        if not os.path.exists(self.ledger_path):
            df = pd.DataFrame(columns=[
                'timestamp', 'strategy', 'symbol', 'action', 
                'price', 'quantity', 'cost', 'commission', 'pnl'
            ])
            df.to_csv(self.ledger_path, index=False, encoding="utf-8-sig")

    def record_trade(self, strategy, symbol, action, price, quantity, commission=0.0):
        """记录一笔交易"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cost = price * quantity
        
        # 简单逻辑：如果是卖出，计算收益（此处需更复杂的匹配逻辑，目前仅记录流水）
        pnl = 0.0 
        
        new_entry = {
            'timestamp': timestamp,
            'strategy': strategy,
            'symbol': symbol,
            'action': action,
            'price': price,
            'quantity': quantity,
            'cost': cost,
            'commission': commission,
            'pnl': pnl
        }
        
        df = pd.read_csv(self.ledger_path)
        df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
        df.to_csv(self.ledger_path, index=False, encoding="utf-8-sig")
        print(f"✅ [财务记录] {action} {symbol}: 价格 {price}, 数量 {quantity}")

    def generate_report(self):
        """生成财务月报/日报摘要"""
        if not os.path.exists(self.ledger_path):
            return "无交易记录"
            
        df = pd.read_csv(self.ledger_path)
        total_commission = df['commission'].sum()
        total_trades = len(df)
        
        report = f"""
======= [Enterprise Finance Summary] =======
Total Trades: {total_trades}
Total Commission: {total_commission:.2f} CNY
Last Trade: {df.iloc[-1]['timestamp'] if not df.empty else 'N/A'}
============================================
"""
        return report

if __name__ == "__main__":
    pm = PortfolioManager()
    # 模拟一笔初始化记录（演示用）
    # pm.record_trade("TrendModel", "000001", "BUY", 12.5, 1000, 3.75)
    print(pm.generate_report())
