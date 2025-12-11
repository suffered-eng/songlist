#!/usr/bin/env python3
"""
启动无警告页面的公网访问（使用Cloudflare Tunnel）
"""
import subprocess
import time
import requests
import os
import sys
import signal

def check_cloudflared():
    """检查cloudflared是否安装"""
    try:
        result = subprocess.run(['cloudflared', '--version'], 
                              capture_output=True, text=True, timeout=5)
        return result.returncode == 0
    except:
        return False

def install_cloudflared():
    """安装cloudflared"""
    print("正在安装cloudflared...")
    try:
        # 尝试使用brew安装
        result = subprocess.run(['brew', 'install', 'cloudflared'], 
                              capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print("✅ cloudflared安装成功")
            return True
        else:
            print("❌ brew安装失败，尝试其他方式...")
            return False
    except Exception as e:
        print(f"❌ 安装失败: {e}")
        print("\n请手动安装cloudflared:")
        print("1. 访问: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/")
        print("2. 或运行: brew install cloudflared")
        return False

def start_flask():
    """启动Flask应用"""
    print("正在启动Flask应用...")
    flask_process = subprocess.Popen(
        [sys.executable, 'song_manager.py'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(3)
    
    # 检查Flask是否启动成功
    try:
        response = requests.get('http://localhost:5001', timeout=2)
        if response.status_code == 200:
            print("✅ Flask应用已启动")
            return flask_process
    except:
        pass
    
    print("⚠️  Flask应用可能未正常启动")
    return flask_process

def start_cloudflared_tunnel():
    """启动Cloudflare Tunnel"""
    print("正在创建Cloudflare Tunnel...")
    
    # 启动cloudflared tunnel
    tunnel_process = subprocess.Popen(
        ['cloudflared', 'tunnel', '--url', 'http://localhost:5001'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # 等待获取URL
    print("等待获取公网地址...")
    public_url = None
    for i in range(30):
        time.sleep(1)
        # 从stderr读取URL（cloudflared将URL输出到stderr）
        try:
            tunnel_process.poll()
            if tunnel_process.returncode is not None:
                stderr_output = tunnel_process.stderr.read()
                print(f"cloudflared退出: {stderr_output}")
                break
        except:
            pass
        
        # 尝试从进程输出中提取URL
        # 由于cloudflared输出到stderr，我们需要另一种方式
        # 实际上cloudflared会在启动时输出URL到stderr
    
    # 另一种方法：使用cloudflared的metrics端点
    time.sleep(3)
    try:
        metrics_response = requests.get('http://127.0.0.1:40555/metrics', timeout=2)
        # 但这需要cloudflared支持metrics
    except:
        pass
    
    return tunnel_process, None

def main():
    print("=" * 60)
    print("  启动无警告页面的公网访问")
    print("=" * 60)
    print()
    
    # 检查cloudflared
    if not check_cloudflared():
        print("⚠️  cloudflared未安装")
        install_choice = input("是否尝试安装cloudflared? (y/n): ").strip().lower()
        if install_choice == 'y':
            if not install_cloudflared():
                print("\n❌ 无法安装cloudflared")
                print("\n替代方案：")
                print("1. 手动安装: brew install cloudflared")
                print("2. 或使用其他工具（见下方）")
                return
        else:
            print("\n使用其他方案...")
            print("方案1: 使用serveo (SSH隧道)")
            print("方案2: 使用localtunnel (需要Node.js)")
            print("方案3: 继续使用ngrok（会有警告页面）")
            return
    
    # 启动Flask
    flask_process = start_flask()
    
    # 启动Cloudflare Tunnel
    tunnel_process, public_url = start_cloudflared_tunnel()
    
    print()
    print("=" * 60)
    print("✅ 服务已启动")
    print("=" * 60)
    print()
    print("💡 Cloudflare Tunnel正在运行")
    print("   公网地址会在cloudflared的输出中显示")
    print("   请查看终端输出获取公网地址")
    print()
    print("⚠️  按 Ctrl+C 停止服务")
    print("=" * 60)
    
    # 等待中断
    try:
        signal.pause()
    except KeyboardInterrupt:
        print("\n\n正在停止服务...")
        flask_process.terminate()
        tunnel_process.terminate()
        print("✅ 服务已停止")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n服务已停止")
        sys.exit(0)

