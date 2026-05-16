import subprocess
import sys
import os
from datetime import datetime

class CommandCenter:
    def __init__(self):
        self.root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    def run_task(self, name, path):
        print(f"\n🚀 [执行任务] {name} ...")
        result = subprocess.run([sys.executable, os.path.join(self.root, path)], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {name} 执行成功。")
            return result.stdout
        else:
            print(f"❌ {name} 执行失败。")
            print(result.stderr)
            return None

    def daily_workflow(self):
        print(f"======= 📅 {datetime.now().strftime('%Y-%m-%d')} 企业自动化工作流 =======")
        
        # 1. 数据更新
        self.run_task("同步股票列表", "data/fetcher.py")
        
        # 2. 市场扫描 (此处使用我们之前写的全市场扫描逻辑)
        scan_output = self.run_task("全量市场信号扫描", "trading/scanner.py")
        if scan_output:
            print("扫描结果摘要:")
            # 提取包含 '发现信号' 的行
            signals = [line for line in scan_output.split('\n') if '发现信号' in line]
            if not signals:
                print("  今日无交易信号。")
            else:
                for s in signals: print(f"  {s}")
        
        # 3. 财务对账
        self.run_task("生成财务报告", "finance/portfolio_manager.py")
        
        print("\n工作流执行完毕。")

if __name__ == "__main__":
    cc = CommandCenter()
    cc.daily_workflow()
