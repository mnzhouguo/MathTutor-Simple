#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
停止前后端服务的便捷脚本
仅停止项目相关的服务，不影响系统其他进程
"""

import os
import sys
import subprocess
import platform
import time

def find_process_on_port(port):
    """查找指定端口的进程"""
    try:
        if platform.system() == "Windows":
            # Windows系统查找端口进程
            result = subprocess.run(
                f'netstat -aon | findstr ":{port}"',
                shell=True,
                capture_output=True,
                text=True
            )

            if result.returncode == 0 and result.stdout.strip():
                # 解析输出获取PID
                for line in result.stdout.strip().split('\n'):
                    if f':{port}' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            print(f"🔍 找到端口{port}的进程 PID: {pid}")
                            return pid
        else:
            # Unix/Linux系统
            result = subprocess.run(
                f'lsof -ti:{port}',
                shell=True,
                capture_output=True,
                text=True
            )

            if result.returncode == 0 and result.stdout.strip():
                pid = result.stdout.strip().split('\n')[0]
                print(f"🔍 找到端口{port}的进程 PID: {pid}")
                return pid
    except Exception as e:
        print(f"⚠️  查找端口{port}进程时出错: {e}")

    return None

def stop_process_by_pid(pid, description=""):
    """根据PID停止进程"""
    try:
        if not pid:
            return False

        pid = int(pid)

        if platform.system() == "Windows":
            result = subprocess.run(f'taskkill /F /PID {pid}', shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ 已停止{description}进程 (PID: {pid})")
                return True
            else:
                print(f"⚠️  停止{description}进程失败: {result.stderr}")
                return False
        else:
            result = subprocess.run(f'kill -9 {pid}', shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ 已停止{description}进程 (PID: {pid})")
                return True
            else:
                print(f"⚠️  停止{description}进程失败: {result.stderr}")
                return False
    except ValueError:
        print(f"❌ 无效的PID: {pid}")
        return False
    except Exception as e:
        print(f"❌ 停止进程时出错: {e}")
        return False

def stop_service_by_name_patterns():
    """通过进程名模式停止服务"""
    if platform.system() == "Windows":
        # Windows: 停止特定的Node.js和Python进程
        print("\n🔍 查找项目相关进程...")

        # 查找包含特定关键字的进程
        keywords = ['python.*main.py', 'npm.*run.*dev', 'vite', 'node.*vue']

        for keyword in keywords:
            try:
                # 使用wmic查找进程
                result = subprocess.run(
                    f'wmic process where "commandline like \'%{keyword}%\'" get processid,commandline',
                    shell=True,
                    capture_output=True,
                    text=True
                )

                if result.stdout.strip():
                    lines = result.stdout.strip().split('\n')[1:]  # 跳过标题行
                    for line in lines:
                        if line.strip():
                            parts = line.split(None, 1)
                            if len(parts) >= 2:
                                cmdline = parts[1].lower()
                                pid = parts[0] if parts[0].isdigit() else None

                                if pid and any(k in cmdline for k in keyword.split('.*')):
                                    print(f"🔍 找到项目进程: {cmdline[:50]}... (PID: {pid})")
                                    stop_process_by_pid(pid, "项目")
            except Exception as e:
                print(f"⚠️  查找进程模式 '{keyword}' 时出错: {e}")

def main():
    """主函数"""
    print("🛑 停止数学题目AI解析器服务（仅前端+后端）...")
    print("=" * 60)

    stopped_count = 0

    # 方法1: 按端口停止
    print("\n📍 方法1: 按端口停止服务")
    print("-" * 30)

    # 停止后端服务 (端口5000)
    backend_pid = find_process_on_port(5000)
    if backend_pid:
        if stop_process_by_pid(backend_pid, "后端"):
            stopped_count += 1
    else:
        print("📍 端口5000没有运行的后端服务")

    # 停止前端服务 (端口5173)
    frontend_pid = find_process_on_port(5173)
    if frontend_pid:
        if stop_process_by_pid(frontend_pid, "前端"):
            stopped_count += 1
    else:
        print("📍 端口5173没有运行的前端服务")

    # 方法2: 按进程名停止（备用）
    print("\n🔍 方法2: 按进程名查找项目服务")
    print("-" * 30)

    if platform.system() == "Windows":
        stop_service_by_name_patterns()

    # 等待进程完全退出
    time.sleep(1)

    # 验证停止结果
    print("\n🔍 验证停止结果...")
    print("-" * 30)

    backend_still_running = find_process_on_port(5000)
    frontend_still_running = find_process_on_port(5173)

    if not backend_still_running and not frontend_still_running:
        print("✅ 所有项目服务已成功停止!")
        if stopped_count > 0:
            print(f"🎯 共停止了 {stopped_count} 个服务进程")
    else:
        print("⚠️  部分服务可能仍在运行:")
        if backend_still_running:
            print(f"   - 后端服务 (端口5000): PID {backend_still_running}")
        if frontend_still_running:
            print(f"   - 前端服务 (端口5173): PID {frontend_still_running}")

        print("\n💡 提示:")
        print("   1. 你可以手动在终端中按 Ctrl+C 停止服务")
        print("   2. 或使用任务管理器结束相应进程")
        print("   3. 重启开发服务器可以完全清理")

    print("\n🔒 仅停止了项目相关服务，系统其他进程不受影响")
    print("👋 停止操作完成!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 停止操作已取消")
    except Exception as e:
        print(f"\n❌ 停止服务时发生错误: {e}")
        print("💡 你可以手动重启开发环境来清理所有进程")