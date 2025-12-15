#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试启动脚本
"""

import os
import sys
import platform

print("🚀 测试启动脚本...")
print(f"操作系统: {platform.system()}")
print(f"Python版本: {sys.version}")
print(f"当前目录: {os.getcwd()}")

# 测试编码
try:
    print("🔍 测试中文输出: 你好世界")
    print("🔍 测试emoji: 🚀🎯✅")
except Exception as e:
    print(f"❌ 编码测试失败: {e}")

# 测试导入
try:
    from backend.main import main
    print("✅ 后端模块导入成功")
except Exception as e:
    print(f"❌ 后端模块导入失败: {e}")

# 测试后端直接启动
try:
    print("\n🚀 启动后端服务...")
    if platform.system() == "Windows":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
        os.environ['PYTHONIOENCODING'] = 'utf-8'

    main()
except KeyboardInterrupt:
    print("\n👋 服务已停止")
except Exception as e:
    print(f"❌ 启动失败: {e}")
    import traceback
    traceback.print_exc()