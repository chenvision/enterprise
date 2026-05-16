import backtrader as bt
import pandas as pd
import os
from multi_factor_strategy import MultiFactorStrategy

def optimize_params(csv_path):
    cerebro = bt.Cerebro(optreturn=False)
    
    # 添加优化策略
    cerebro.optstrategy(
        MultiFactorStrategy,
        pfast=[5, 10, 15],
        pslow=[20, 30, 60],
        atr_mult=[1.5, 2.0, 2.5]
    )

    dataframe = pd.read_csv(csv_path, parse_dates=['日期'])
    dataframe.rename(columns={'日期': 'datetime', '开盘': 'open', '最高': 'high', '最低': 'low', '收盘': 'close', '成交量': 'volume'}, inplace=True)
    dataframe.set_index('datetime', inplace=True)
    cols = ['open', 'high', 'low', 'close', 'volume']
    dataframe[cols] = dataframe[cols].apply(pd.to_numeric, errors='coerce')
    
    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)
    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.0003)
    
    print("开始格点搜索优化 (Grid Search)...")
    opt_runs = cerebro.run()

    final_results = []
    for run in opt_runs:
        for strategy in run:
            p = strategy.params
            final_results.append({
                'pfast': p.pfast,
                'pslow': p.pslow,
                'atr_mult': p.atr_mult,
                'final_value': strategy.broker.getvalue()
            })

    # 排序并展示结果
    df_results = pd.DataFrame(final_results)
    df_results = df_results.sort_values(by='final_value', ascending=False)
    print("\n--- 优化结果 Top 5 ---")
    print(df_results.head(5))
    return df_results.iloc[0]

if __name__ == "__main__":
    path = "enterprise/data/raw/000001_daily.csv"
    best = optimize_params(path)
    print(f"\n最佳参数组合: pfast={best['pfast']}, pslow={best['pslow']}, atr_mult={best['atr_mult']}")
