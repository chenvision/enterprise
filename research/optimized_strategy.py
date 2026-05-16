import backtrader as bt
import pandas as pd
import os

class AdvancedSmaStrategy(bt.Strategy):
    params = (
        ('pfast', 10),      # 短期均线
        ('pslow', 30),      # 长期均线
        ('pfilter', 200),   # 趋势过滤线 (200日线)
        ('atr_period', 14), # ATR周期
        ('atr_mult', 2.0),  # ATR止损倍数
    )

    def __init__(self):
        # 均线交叉指标
        self.sma_fast = bt.ind.SMA(period=self.params.pfast)
        self.sma_slow = bt.ind.SMA(period=self.params.pslow)
        self.crossover = bt.ind.CrossOver(self.sma_fast, self.sma_slow)
        
        # 趋势过滤：价格必须在200日线之上才允许买入
        self.sma_filter = bt.ind.SMA(period=self.params.pfilter)
        
        # 风险管理指标：ATR (Average True Range)
        self.atr = bt.ind.ATR(period=self.params.atr_period)
        
        self.buy_price = None
        self.stop_loss = None

    def next(self):
        # 如果当前无持仓
        if not self.position:
            # 条件：均线金叉 + 价格在200日趋势线之上 (牛市环境)
            if self.crossover > 0 and self.data.close[0] > self.sma_filter[0]:
                self.buy()
                self.buy_price = self.data.close[0]
                # 设置初始止损：买入价 - N倍ATR
                self.stop_loss = self.buy_price - (self.atr[0] * self.params.atr_mult)
        
        # 如果当前有持仓
        else:
            # 退出条件1：均线死叉 (策略失效)
            if self.crossover < 0:
                self.close()
            
            # 退出条件2：动态止损/止盈 (风险管理)
            elif self.data.close[0] < self.stop_loss:
                self.close()
            
            # 退出条件3：趋势反转过滤
            elif self.data.close[0] < self.sma_filter[0]:
                self.close()

def run_optimized_backtest(csv_path):
    cerebro = bt.Cerebro()
    cerebro.addstrategy(AdvancedSmaStrategy)

    # 数据预处理
    dataframe = pd.read_csv(csv_path, parse_dates=['日期'])
    dataframe.rename(columns={
        '日期': 'datetime', '开盘': 'open', '最高': 'high',
        '最低': 'low', '收盘': 'close', '成交量': 'volume'
    }, inplace=True)
    dataframe.set_index('datetime', inplace=True)
    cols = ['open', 'high', 'low', 'close', 'volume']
    dataframe[cols] = dataframe[cols].apply(pd.to_numeric, errors='coerce')

    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)

    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.0003) # 模拟A股印花税+佣金 (万三)
    cerebro.addsizer(bt.sizers.PercentSizer, percents=90)
    
    print(f'初始资金: {cerebro.broker.getvalue():.2f}')
    cerebro.run()
    print(f'最终资金: {cerebro.broker.getvalue():.2f}')

if __name__ == "__main__":
    data_file = "enterprise/data/raw/000001_daily.csv"
    if os.path.exists(data_file):
        run_optimized_backtest(data_file)
    else:
        print("未找到测试数据")
