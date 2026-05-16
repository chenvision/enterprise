import backtrader as bt
import pandas as pd
import os

class SmaCross(bt.Strategy):
    params = (('pfast', 10), ('pslow', 30),)

    def __init__(self):
        sma1 = bt.ind.SMA(period=self.params.pfast)
        sma2 = bt.ind.SMA(period=self.params.pslow)
        self.crossover = bt.ind.CrossOver(sma1, sma2)

    def next(self):
        if not self.position:
            if self.crossover > 0:
                self.buy()
        elif self.crossover < 0:
            self.close()

def run_backtest(csv_path):
    cerebro = bt.Cerebro()
    cerebro.addstrategy(SmaCross)

    # 加载数据
    dataframe = pd.read_csv(csv_path, parse_dates=['日期'])
    dataframe.rename(columns={
        '日期': 'datetime',
        '开盘': 'open',
        '最高': 'high',
        '最低': 'low',
        '收盘': 'close',
        '成交量': 'volume'
    }, inplace=True)
    dataframe.set_index('datetime', inplace=True)
    
    # 确保数据列是 float 类型
    cols = ['open', 'high', 'low', 'close', 'volume']
    dataframe[cols] = dataframe[cols].apply(pd.to_numeric, errors='coerce')

    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)

    cerebro.broker.setcash(100000.0)
    cerebro.addsizer(bt.sizers.PercentSizer, percents=90)
    
    print(f'初始资金: {cerebro.broker.getvalue():.2f}')
    cerebro.run()
    print(f'最终资金: {cerebro.broker.getvalue():.2f}')

if __name__ == "__main__":
    data_file = "enterprise/data/raw/000001_daily.csv"
    if os.path.exists(data_file):
        run_backtest(data_file)
    else:
        print("未找到测试数据，请先运行 fetcher.py")
