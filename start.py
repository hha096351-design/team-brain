"""
TeamBrain 启动脚本

快速启动智慧大脑服务
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

# 导入并启动应用
from app.main import main

if __name__ == "__main__":
    main()
