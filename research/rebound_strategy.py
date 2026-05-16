import backtrader as bt
import pandas as pd
import os

class OversoldReboundStrategy(bt.Strategy):
    params = (
        ('rsi_period', 14),
        ('rsi_lower', 30),      # RSI 低于 30 视为超跌
        ('rsi_upper', 70),      # RSI 高于 70 视为超买（止盈参考）
        ('atr_period', 14),
        ('atr_mult', 1.5),      # 止损倍数
        ('hold_days', 5),       # 预期反弹持仓天数
    )

    def __init__(self):
        self.rsi = bt.ind.RSI(period=self.params.rsi_period)
        self.atr = bt.ind.ATR(period=self.params.atr_period)
        
        self.buy_date = None
        self.stop_loss = None

    def next(self):
        if not self.position:
            # 超跌反弹逻辑：RSI 跌破 30 后开始掉头或出现缩量止跌信号
            # 简化逻辑：RSI < 30 且 今日收盘价 > 昨日最高价 (初步止跌回升)
            if self.rsi[0] < self.params.rsi_lower and self.data.close[0] > self.data.high[-1]:
                self.buy()
                self.buy_date = len(self)
                self.stop_loss = self.data.close[0] - (self.atr[0] * self.params.atr_mult)
        else:
            # 退出逻辑1：达到预期反弹天数
            if len(self) - self.buy_date >= self.params.hold_days:
                self.close()
            
            # 退出逻辑2：触碰止损
            elif self.data.close[0] < self.stop_loss:
                self.close()
            
            # 退出逻辑3：RSI 回升至超买区或中轴
            elif self.rsi[0] > 50:
                self.close()

def run_rebound_backtest(csv_path):
    cerebro = bt.Cerebro()
    cerebro.addstrategy(OversoldReboundStrategy)

    dataframe = pd.read_csv(csv_path, parse_dates=['日期'])
    dataframe.rename(columns={'日期': 'datetime', '开盘': 'open', '最高': 'high', '最低': 'low', '收盘': 'close', '成交量': 'volume'}, inplace=True)
    dataframe.set_index('datetime', inplace=True)
    cols = ['open', 'high', 'low', 'close', 'volume']
    dataframe[cols] = dataframe[cols].apply(pd.to_numeric, errors='coerce')

    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)

    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.0003)
    cerebro.addsizer(bt.sizers.PercentSizer, percents=90)
    
    print(f'初始资金: {cerebro.broker.getvalue():.2f}')
    cerebro.run()
    print(f'最终资金: {cerebro.broker.getvalue():.2f}')

if __name__ == "__main__":
    data_file = "enterprise/data/raw/000001_daily.csv"
    if os.path.exists(data_file):
        run_rebound_backtest(data_file)
    else:
        print("未找到测试数据")
