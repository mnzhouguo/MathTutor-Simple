#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动后端服务的便捷脚本
"""

import sys
import os
import io
import platform

# Windows系统编码处理
if platform.system() == "Windows":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# 添加项目根目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入并运行后端
from backend.main import main

if __name__ == '__main__':
    main()