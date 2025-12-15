#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
启动前端Vue应用的便捷脚本
"""

import os
import sys
import subprocess
import platform

def run_command(command, cwd=None):
    """运行系统命令"""
    try:
        if platform.system() == "Windows":
            # Windows系统
            subprocess.run(command, shell=True, cwd=cwd, check=True)
        else:
            # Linux/Mac系统
            subprocess.run(command, shell=True, cwd=cwd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ 命令执行失败: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"❌ 找不到命令: {command}")
        sys.exit(1)

def main():
    """主函数"""
    print("🚀 Vue前端应用启动中...")
    print("📍 当前目录:", os.getcwd())

    # Vue应用目录
    vue_app_dir = "vue-app"

    # 检查Vue应用目录是否存在
    if not os.path.exists(vue_app_dir):
        print(f"❌ 错误: 找不到 {vue_app_dir} 目录")
        print("请确保在项目根目录下运行此脚本")
        sys.exit(1)

    # 切换到Vue应用目录
    os.chdir(vue_app_dir)
    print(f"📂 切换到目录: {os.getcwd()}")

    # 检查package.json是否存在
    if not os.path.exists("package.json"):
        print("❌ 错误: 找不到 package.json 文件")
        print("请确保这是一个Vue项目")
        sys.exit(1)

    # 检查node_modules是否存在
    if not os.path.exists("node_modules"):
        print("📦 检测到缺少依赖，正在安装...")
        run_command("npm install")
        print("✅ 依赖安装完成")

    print("\n🎯 启动Vue开发服务器...")
    print("📖 前端应用将运行在: http://localhost:5173")
    print("🔗 后端API地址: http://localhost:5000")
    print("\n💡 提示:")
    print("   - 按 Ctrl+C 停止服务")
    print("   - 修改代码后会自动刷新")
    print("   - 确保后端服务也已启动")
    print("-" * 50)

    # 启动Vue开发服务器
    try:
        run_command("npm run dev")
    except KeyboardInterrupt:
        print("\n\n✅ 前端服务已停止")
        print("👋 感谢使用!")

if __name__ == "__main__":
    main()