#!/usr/bin/env python3
"""
一键启动歌曲管理系统并创建公网访问链接
"""
import subprocess
import time
import requests
import json
import os
import sys
import signal

def get_ngrok_url():
    """获取ngrok公网地址"""
    try:
        response = requests.get('http://localhost:4040/api/tunnels', timeout=2)
        data = response.json()
        tunnels = data.get('tunnels', [])
        for tunnel in tunnels:
            if tunnel.get('proto') == 'https':
                return tunnel.get('public_url')
    except:
        pass
    return None

def main():
    print("=" * 60)
    print("  歌曲管理系统 - 公网访问启动")
    print("=" * 60)
    print()
    
    # 检查ngrok是否已配置
    ngrok_config_path = os.path.expanduser('~/.ngrok2/ngrok.yml')
    if not os.path.exists(ngrok_config_path):
        print("⚠️  首次使用需要设置ngrok authtoken")
        print()
        print("请按以下步骤操作：")
        print("1. 访问 https://dashboard.ngrok.com/signup 注册账号（免费）")
        print("2. 登录后访问 https://dashboard.ngrok.com/get-started/your-authtoken")
        print("3. 复制你的 authtoken")
        print()
        authtoken = input("请输入你的 ngrok authtoken（直接回车跳过）: ").strip()
        if authtoken:
            try:
                ngrok_path = os.path.join(os.path.dirname(__file__), 'ngrok')
                result = subprocess.run([ngrok_path, 'config', 'add-authtoken', authtoken], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    print("✅ authtoken 设置成功！")
                else:
                    print("❌ 设置失败，请手动运行: ./ngrok config add-authtoken YOUR_TOKEN")
            except Exception as e:
                print(f"❌ 设置失败: {e}")
        print()
    
    # 启动Flask应用
    print("正在启动Flask应用...")
    flask_process = subprocess.Popen(
        [sys.executable, 'song_manager.py'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(2)
    
    # 启动ngrok
    print("正在创建公网访问链接...")
    ngrok_path = os.path.join(os.path.dirname(__file__), 'ngrok')
    if not os.path.exists(ngrok_path):
        print("❌ 找不到ngrok，请确保ngrok文件在当前目录")
        flask_process.terminate()
        return
    
    ngrok_process = subprocess.Popen(
        [ngrok_path, 'http', '5001'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(3)
    
    # 获取公网地址
    public_url = None
    for i in range(10):
        public_url = get_ngrok_url()
        if public_url:
            break
        time.sleep(1)
    
    if public_url:
        print()
        print("=" * 60)
        print("✅ 启动成功！")
        print("=" * 60)
        print()
        print(f"🌐 本地访问: http://localhost:5001")
        print(f"🌍 公网访问: {public_url}")
        print()
        print("💡 将公网地址分享给朋友即可访问！")
        print()
        print("⚠️  提示：")
        print("   - 关闭此窗口将停止服务")
        print("   - 免费版链接会在重启后变化")
        print("   - 按 Ctrl+C 停止服务")
        print()
        print("=" * 60)
        print()
        
        # 尝试打开浏览器
        try:
            import webbrowser
            webbrowser.open(public_url)
        except:
            pass
        
        # 等待中断信号
        try:
            signal.pause()
        except KeyboardInterrupt:
            print("\n\n正在停止服务...")
            flask_process.terminate()
            ngrok_process.terminate()
            print("✅ 服务已停止")
    else:
        print("❌ 无法获取公网地址")
        print("请检查：")
        print("1. ngrok是否已正确配置authtoken")
        print("2. 端口5001是否被占用")
        flask_process.terminate()
        ngrok_process.terminate()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n正在停止服务...")
        sys.exit(0)

