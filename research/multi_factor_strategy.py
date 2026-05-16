import backtrader as bt
import pandas as pd
import os

class MultiFactorStrategy(bt.Strategy):
    params = (
        ('pfast', 10), ('pslow', 30), ('pfilter', 200),
        ('atr_period', 14), ('atr_mult', 2.0),
        ('vol_period', 5),  # 成交量均线周期
    )

    def __init__(self):
        # 1. 价格趋势因子
        self.sma_fast = bt.ind.SMA(period=self.params.pfast)
        self.sma_slow = bt.ind.SMA(period=self.params.pslow)
        self.sma_filter = bt.ind.SMA(period=self.params.pfilter)
        self.crossover = bt.ind.CrossOver(self.sma_fast, self.sma_slow)
        
        # 2. 风险管理因子
        self.atr = bt.ind.ATR(period=self.params.atr_period)
        
        # 3. 成交量因子 (Direction 3: Volume Integration)
        # 策略：买入时成交量需大于过去5日平均成交量的1.2倍 (放量突破)
        self.vol_sma = bt.ind.SMA(self.data.volume, period=self.params.vol_period)
        
        self.stop_loss = None

    def next(self):
        if not self.position:
            # 综合信号：金叉 + 趋势向上 + 放量确认
            vol_confirmation = self.data.volume[0] > self.vol_sma[0] * 1.2
            
            if self.crossover > 0 and self.data.close[0] > self.sma_filter[0] and vol_confirmation:
                self.buy()
                self.stop_loss = self.data.close[0] - (self.atr[0] * self.params.atr_mult)
        else:
            # 动态跟踪止损 (提高止损位)
            new_stop = self.data.close[0] - (self.atr[0] * self.params.atr_mult)
            if new_stop > self.stop_loss:
                self.stop_loss = new_stop
                
            if self.crossover < 0 or self.data.close[0] < self.stop_loss or self.data.close[0] < self.sma_filter[0]:
                self.close()

def run_backtest(csv_path, strategy_class=MultiFactorStrategy, **kwargs):
    cerebro = bt.Cerebro()
    cerebro.addstrategy(strategy_class, **kwargs)
    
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
    
    results = cerebro.run()
    return cerebro.broker.getvalue()

if __name__ == "__main__":
    path = "enterprise/data/raw/000001_daily.csv"
    final_val = run_backtest(path)
    print(f"多因子策略最终资金: {final_val:.2f}")
