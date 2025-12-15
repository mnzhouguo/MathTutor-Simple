#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Windows系统编码处理 - 必须在最前面
import sys
import os
import io
import platform

if platform.system() == "Windows":
    # 设置控制台输出编码为UTF-8
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'

"""
同时启动前后端服务的便捷脚本
"""

import subprocess
import time
import threading
from pathlib import Path

def run_command_async(command, cwd=None, name=""):
    """异步运行系统命令"""
    try:
        # 设置环境变量确保UTF-8编码
        env = os.environ.copy()
        if platform.system() == "Windows":
            env["PYTHONIOENCODING"] = "utf-8"
            # Windows系统
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                encoding='utf-8',
                errors='replace',
                env=env
            )
        else:
            # Linux/Mac系统
            process = subprocess.Popen(
                command,
                shell=True,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                env=env
            )

        # 实时输出日志
        while True:
            line = process.stdout.readline()
            if not line:
                break
            if line.strip():
                print(f"[{name}] {line.strip()}")

        process.stdout.close()
        return_code = process.wait()

        if return_code:
            print(f"❌ {name} 进程异常退出，返回码: {return_code}")
        else:
            print(f"✅ {name} 进程正常结束")

    except Exception as e:
        print(f"❌ 启动 {name} 失败: {e}")

def main():
    """主函数"""
    print("🚀 启动数学题目AI解析器完整应用...")
    print("=" * 60)

    # 检查项目结构
    if not os.path.exists("backend") or not os.path.exists("vue-app"):
        print("❌ 错误: 项目结构不完整")
        print("请确保项目根目录包含 backend 和 vue-app 目录")
        sys.exit(1)

    # 后端启动命令
    backend_command = "python backend/main.py"
    if platform.system() == "Windows":
        backend_command = "D:/anaconda3/python.exe backend/main.py"

    # 前端启动命令
    frontend_command = "npm run dev"

    # 检查前端依赖
    if not os.path.exists("vue-app/node_modules"):
        print("📦 检测到前端缺少依赖，正在安装...")
        subprocess.run("npm install", shell=True, cwd="vue-app", check=True)
        print("✅ 前端依赖安装完成")

    print("\n🎯 启动服务中...")
    print("-" * 60)

    # 创建线程来运行前后端
    backend_thread = threading.Thread(
        target=run_command_async,
        args=(backend_command, ".", "后端"),
        daemon=True
    )

    frontend_thread = threading.Thread(
        target=run_command_async,
        args=(frontend_command, "vue-app", "前端"),
        daemon=True
    )

    try:
        # 启动后端
        print("🔧 启动后端服务...")
        backend_thread.start()
        time.sleep(3)  # 等待后端启动

        # 启动前端
        print("🎨 启动前端服务...")
        frontend_thread.start()

        print("\n" + "=" * 60)
        print("🎉 应用启动完成!")
        print("📖 前端地址: http://localhost:5173")
        print("🔗 后端API:  http://localhost:5000")
        print("📚 API文档:  http://localhost:5000")
        print("\n💡 使用提示:")
        print("   - 在浏览器中打开前端地址开始使用")
        print("   - 按 Ctrl+C 停止所有服务")
        print("   - 查看上方日志了解服务状态")
        print("=" * 60)

        # 保持主线程运行
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n🛑 正在停止所有服务...")
        print("👋 感谢使用数学题目AI解析器!")
        sys.exit(0)

if __name__ == "__main__":
    main()