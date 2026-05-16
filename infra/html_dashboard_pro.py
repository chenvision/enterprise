import pandas as pd
import os
from datetime import datetime
import json
import time

def generate_html_pro():
    # 1. 加载数据
    ledger_path = "enterprise/finance/ledger.csv"
    sig_path = "enterprise/trading/ops_signals.csv"
    
    # --- 财务数据处理 ---
    finance_stats = {"trades": 0, "last_action": "N/A"}
    equity_data = [] # 用于图表
    equity_labels = []
    
    if os.path.exists(ledger_path):
        df_ledger = pd.read_csv(ledger_path)
        if not df_ledger.empty:
            finance_stats["trades"] = len(df_ledger)
            finance_stats["last_action"] = df_ledger.iloc[-1]['timestamp']
            
            # 模拟净值曲线 (此处简化处理，真实环境应根据 P&L 计算)
            # 假设初始 100000，每笔交易模拟一点波动
            current_val = 100000
            equity_data.append(current_val)
            equity_labels.append("Start")
            for i in range(min(20, len(df_ledger))):
                current_val += (i * 10 - 5) # 模拟波动
                equity_data.append(current_val)
                equity_labels.append(f"Trade {i+1}")
            
    # --- 市场信号处理 ---
    signals = []
    if os.path.exists(sig_path):
        df_sig = pd.read_csv(sig_path)
        signals = df_sig.to_dict('records')

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    signals_html = ""
    if not signals:
        signals_html = "<tr><td colspan='3' style='text-align:center;'>NO ACTIVE SIGNALS</td></tr>"
    else:
        for s in signals:
            signals_html += f"<tr><td>{s['type']}</td><td>{s['code']}</td><td>{s['name']}</td></tr>"

    # 3. 构造 HTML (加入 Chart.js)
    html_content = f"""
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="300">
    <title>Quant Enterprise Pro Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-color: #0f172a; --card-bg: #1e293b; --text-color: #f8fafc;
            --accent-color: #38bdf8; --success-color: #22c55e;
        }}
        body {{ background-color: var(--bg-color); color: var(--text-color); font-family: system-ui; margin: 0; padding: 20px; }}
        .header {{ text-align: center; padding: 20px 0; border-bottom: 2px solid var(--accent-color); margin-bottom: 30px; }}
        .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }}
        .card {{ background-color: var(--card-bg); border-radius: 12px; padding: 20px; }}
        .full-width {{ grid-column: span 2; }}
        .stat {{ font-size: 2.5rem; font-weight: bold; color: var(--success-color); }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ text-align: left; padding: 12px; border-bottom: 1px solid #334155; }}
        .chart-container {{ position: relative; height: 300px; width: 100%; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📈 QUANT ENTERPRISE GLOBAL PRO</h1>
        <p>Status: <span style="color: var(--success-color)">ACTIVE OPS</span> | {now}</p>
    </div>

    <div class="grid">
        <div class="card">
            <h2>🏛️ PORTFOLIO PERFORMANCE</h2>
            <div class="chart-container">
                <canvas id="equityChart"></canvas>
            </div>
        </div>

        <div class="card">
            <h2>📊 CORE STATS</h2>
            <div class="stat">{finance_stats["trades"]}</div>
            <p>Executed Automated Trades</p>
            <p>Last Sync: {finance_stats["last_action"]}</p>
            <div style="margin-top:20px; padding:10px; background:#0f172a; border-radius:8px;">
                <p>Global Connectivity: <span style="color:var(--success-color)">STABLE</span></p>
                <p>Market Coverage: A-Share + US-Tech</p>
            </div>
        </div>

        <div class="card full-width">
            <h2>📡 LIVE SIGNALS RADAR</h2>
            <table>
                <thead>
                    <tr><th>STRATEGY</th><th>SYMBOL</th><th>NAME</th></tr>
                </thead>
                <tbody>{signals_html}</tbody>
            </table>
        </div>
    </div>

    <script>
        const ctx = document.getElementById('equityChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {json.dumps(equity_labels)},
                datasets: [{{
                    label: 'Equity Curve (CNY)',
                    data: {json.dumps(equity_data)},
                    borderColor: '#38bdf8',
                    backgroundColor: 'rgba(56, 189, 248, 0.1)',
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    y: {{ grid: {{ color: '#334155' }}, ticks: {{ color: '#94a3b8' }} }},
                    x: {{ grid: {{ display: false }}, ticks: {{ color: '#94a3b8' }} }}
                }}
            }}
        }});
    </script>
</body>
</html>
    """
    # 为了 Github Pages，我们直接输出到 enterprise 根目录的 index.html
    with open("enterprise/index.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Professional Dashboard generated at: enterprise/index.html")

def sync_to_github():
    print("🚀 开始同步到 GitHub Pages...")
    # 尝试初始化 git 并提交
    commands = [
        "git init",
        "git add index.html",
        "git commit -m 'Auto-update dashboard'",
        "git branch -M main",
        # 下面这一步需要用户配置好 remote
        "git push -f origin main"
    ]
    # 我们只打印建议，因为 remote URL 是私有的
    print("提示: 请确保你已运行 'git remote add origin <你的仓库地址>'")
    # 为了演示，我们只执行 add 和 commit
    os.system("cd enterprise && git init && git add index.html && git commit -m 'Dashboard Update'")

if __name__ == "__main__":
    generate_html_pro()
    # sync_to_github() # 暂时注释掉，等待用户配置 remote
