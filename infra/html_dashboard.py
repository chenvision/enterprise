import pandas as pd
import os
from datetime import datetime
import time

def generate_html():
    # 1. 加载数据
    ledger_path = "enterprise/finance/ledger.csv"
    sig_path = "enterprise/trading/ops_signals.csv"
    
    finance_stats = {"trades": 0, "last_action": "N/A"}
    if os.path.exists(ledger_path):
        df_ledger = pd.read_csv(ledger_path)
        if not df_ledger.empty:
            finance_stats["trades"] = len(df_ledger)
            finance_stats["last_action"] = df_ledger.iloc[-1]['timestamp']
            
    signals = []
    if os.path.exists(sig_path):
        df_sig = pd.read_csv(sig_path)
        signals = df_sig.to_dict('records')

    # 2. 构造 HTML 内容
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    signals_html = ""
    if not signals:
        signals_html = "<tr><td colspan='3' style='text-align:center;'>NO ACTIVE SIGNALS</td></tr>"
    else:
        for s in signals:
            signals_html += f"<tr><td>{s['type']}</td><td>{s['code']}</td><td>{s['name']}</td></tr>"

    html_content = f"""
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="60">
    <title>Quant Enterprise Dashboard</title>
    <style>
        :root {{
            --bg-color: #0f172a;
            --card-bg: #1e293b;
            --text-color: #f8fafc;
            --accent-color: #38bdf8;
            --success-color: #22c55e;
            --danger-color: #ef4444;
        }}
        body {{
            background-color: var(--bg-color);
            color: var(--text-color);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
        }}
        .header {{
            text-align: center;
            padding: 20px 0;
            border-bottom: 2px solid var(--accent-color);
            margin-bottom: 30px;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }}
        .card {{
            background-color: var(--card-bg);
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }}
        .card h2 {{
            margin-top: 0;
            color: var(--accent-color);
            font-size: 1.2rem;
            border-bottom: 1px solid #334155;
            padding-bottom: 10px;
        }}
        .stat {{
            font-size: 2rem;
            font-weight: bold;
            margin: 10px 0;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}
        th, td {{
            text-align: left;
            padding: 12px;
            border-bottom: 1px solid #334155;
        }}
        th {{
            color: #94a3b8;
            font-size: 0.8rem;
            text-transform: uppercase;
        }}
        .status-badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            background-color: var(--success-color);
            font-size: 0.8rem;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #64748b;
            font-size: 0.9rem;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 QUANT ENTERPRISE GLOBAL COMMAND CENTER</h1>
        <p>Status: <span style="color: var(--success-color)">OPERATING</span> | Last Update: {now}</p>
    </div>

    <div class="grid">
        <!-- 财务模块 -->
        <div class="card">
            <h2>🏛️ FINANCIAL SUMMARY</h2>
            <div class="stat">{finance_stats["trades"]}</div>
            <p style="color: #94a3b8">Total Automated Trades</p>
            <p>Last Action: <span style="color: var(--accent-color)">{finance_stats["last_action"]}</span></p>
        </div>

        <!-- 部门状态 -->
        <div class="card">
            <h2>🔌 DEPARTMENT STATUS</h2>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                <div>DATA: <span class="status-badge">ONLINE</span></div>
                <div>RESEARCH: <span class="status-badge">ONLINE</span></div>
                <div>TRADING: <span class="status-badge">ONLINE</span></div>
                <div>FINANCE: <span class="status-badge">ONLINE</span></div>
                <div>INFRA: <span class="status-badge">ONLINE</span></div>
                <div>LEGAL: <span class="status-badge">ONLINE</span></div>
            </div>
        </div>

        <!-- 市场雷达 -->
        <div class="card" style="grid-column: span 2;">
            <h2>📡 MARKET RADAR (LIVE SIGNALS)</h2>
            <table>
                <thead>
                    <tr>
                        <th>Strategy Type</th>
                        <th>Symbol</th>
                        <th>Name</th>
                    </tr>
                </thead>
                <tbody>
                    {signals_html}
                </tbody>
            </table>
        </div>
    </div>

    <div class="footer">
        &copy; 2026 Quant Enterprise - CLI Driven Trading Powerhouse.
    </div>
</body>
</html>
    """
    
    with open("enterprise/infra/dashboard.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML Dashboard generated at: {os.path.abspath('enterprise/infra/dashboard.html')}")

if __name__ == "__main__":
    generate_html()
    # 在生产模式下可以开启循环生成
    # while True:
    #     generate_html()
    #     time.sleep(60)
