# ⚖️ 量化企业标准作业程序 (Quant SOP)

## 1. 投资决策流程 (Investment Decision Logic)
- **硬性过滤：** 所有投资品种必须位于 200 日移动平均线（年线）之上，或 RSI 极度超跌（<30）且出现止跌信号。
- **风险限额：** 单笔交易的最大风险敞口不得超过账户总资金的 2% (基于 ATR 止损计算)。
- **黑名单制度：** 禁止交易 ST 股、退市整理股。

## 2. 数据合规性 (Data Compliance)
- 每日收盘后（15:30 以后）必须运行 `infra/command_center.py` 同步最新行情。
- 数据存储于 `data/raw/`，严禁外部篡改原始 CSV 文件。

## 3. 财务与记账 (Audit & Finance)
- 所有回测及模拟交易必须通过 `finance/portfolio_manager.py` 记录流水。
- 每周末由“老板”进行账目审计，检查 `ledger.csv` 的异常 P&L。

## 4. 紧急避险 (Panic Protocol)
- 若大盘（上证指数）单日下跌超过 3%，停止所有扫描器的买入信号。
