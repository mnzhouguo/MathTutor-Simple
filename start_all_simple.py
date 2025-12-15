#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同时启动前后端服务的便捷脚本
"""

import os
import sys
import subprocess
import platform
import time

def main():
    """主函数"""
    print("启动数学题目AI解析器...")

    # 检查项目结构
    if not os.path.exists("backend") or not os.path.exists("vue-app"):
        print("错误: 项目结构不完整")
        print("请确保项目根目录包含 backend 和 vue-app 目录")
        sys.exit(1)

    # 后端启动命令
    if platform.system() == "Windows":
        backend_command = "start cmd /k \"D:/anaconda3/python.exe backend/main.py\""
        frontend_command = "start cmd /k \"cd vue-app && npm run dev\""
    else:
        backend_command = "gnome-terminal -- python backend/main.py"
        frontend_command = "gnome-terminal -- bash -c 'cd vue-app && npm run dev'"

    print("正在启动服务...")

    # 检查前端依赖
    if not os.path.exists("vue-app/node_modules"):
        print("安装前端依赖...")
        subprocess.run("npm install", shell=True, cwd="vue-app")

    # 启动后端
    print("启动后端服务...")
    subprocess.run(backend_command, shell=True)

    time.sleep(2)

    # 启动前端
    print("启动前端服务...")
    subprocess.run(frontend_command, shell=True)

    print("\n应用启动完成!")
    print("前端地址: http://localhost:5173")
    print("后端API:  http://localhost:5000")

if __name__ == "__main__":
    main()