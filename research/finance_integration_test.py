import backtrader as bt
import pandas as pd
import os
import sys
# 路径兼容处理，确保能导入 finance 模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from finance.portfolio_manager import PortfolioManager

class FinanceIntegratedStrategy(bt.Strategy):
    """
    一个包装类，将回测信号实时反馈给企业财务账本
    """
    def __init__(self):
        self.pm = PortfolioManager()
        # 这里可以使用我们之前的任何逻辑，比如趋势模型
        self.sma_fast = bt.ind.SMA(period=10)
        self.sma_slow = bt.ind.SMA(period=30)
        self.crossover = bt.ind.CrossOver(self.sma_fast, self.sma_slow)

    def notify_order(self, order):
        if order.status in [order.Completed]:
            action = "BUY" if order.isbuy() else "SELL"
            # 只有在真实成交时才记录到账本
            self.pm.record_trade(
                strategy=self.__class__.__name__,
                symbol=self.data._name,
                action=action,
                price=order.executed.price,
                quantity=order.executed.size,
                commission=order.executed.comm
            )

    def next(self):
        if not self.position:
            if self.crossover > 0:
                self.buy()
        elif self.crossover < 0:
            self.close()

if __name__ == "__main__":
    # 测试集成效果
    import backtrader as bt
    cerebro = bt.Cerebro()
    cerebro.addstrategy(FinanceIntegratedStrategy)
    
    path = "enterprise/data/raw/000001_daily.csv"
    if os.path.exists(path):
        df = pd.read_csv(path, parse_dates=['日期'])
        df.rename(columns={'日期': 'datetime', '开盘': 'open', '最高': 'high', '最低': 'low', '收盘': 'close', '成交量': 'volume'}, inplace=True)
        df.set_index('datetime', inplace=True)
        data = bt.feeds.PandasData(dataname=df, name="000001")
        cerebro.adddata(data)
        cerebro.run()
        
        # 打印财务报表
        pm = PortfolioManager()
        print(pm.generate_report())
