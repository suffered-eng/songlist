#!/usr/bin/env python3
"""
使用Serveo创建无警告页面的公网访问
"""
import subprocess
import time
import sys
import signal
import re

def start_serveo():
    """启动Serveo隧道"""
    print("=" * 60)
    print("  启动Serveo隧道（无警告页面）")
    print("=" * 60)
    print()
    
    # 检查Flask是否运行
    try:
        import requests
        response = requests.get('http://localhost:5001', timeout=2)
        if response.status_code == 200:
            print("✅ Flask应用正在运行")
        else:
            print("⚠️  Flask应用可能未正常运行")
    except:
        print("⚠️  无法连接到Flask应用")
        print("   请确保Flask应用正在运行：python3 song_manager.py")
        return
    
    print()
    print("正在创建Serveo隧道...")
    print("💡 提示：首次使用可能需要确认SSH连接")
    print()
    print("=" * 60)
    print()
    
    # 启动SSH隧道
    try:
        process = subprocess.Popen(
            ['ssh', '-R', '80:localhost:5001', 'serveo.net'],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        print("等待获取公网地址...")
        print()
        
        public_url = None
        timeout = 30
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if process.poll() is not None:
                break
            
            # 尝试从输出中读取
            try:
                line = process.stdout.readline()
                if line:
                    print(line.strip())
                    
                    # 查找URL
                    url_match = re.search(r'https://[a-z0-9-]+\.serveo\.net', line)
                    if url_match and not public_url:
                        public_url = url_match.group(0)
                        print()
                        print("=" * 60)
                        print("✅ 公网访问地址（无警告页面）：")
                        print(f"   {public_url}")
                        print()
                        print("💡 这个地址可以直接访问，无需点击警告页面！")
                        print("=" * 60)
                        print()
                        
                        # 保存地址
                        with open('/tmp/serveo_url.txt', 'w') as f:
                            f.write(public_url)
                        
                        # 更新二维码
                        try:
                            import subprocess as sp
                            sp.run([sys.executable, '生成二维码.py', public_url], 
                                  capture_output=True, timeout=5)
                            print("✅ 二维码已更新")
                        except:
                            pass
                        
                        break
            except:
                pass
            
            time.sleep(0.5)
        
        if not public_url:
            print()
            print("⚠️  未能在输出中找到公网地址")
            print("   请查看上方输出，查找类似这样的地址：")
            print("   https://xxxxx.serveo.net")
            print()
            print("   或者手动运行：")
            print("   ssh -R 80:localhost:5001 serveo.net")
        
        print()
        print("⚠️  按 Ctrl+C 停止服务")
        print()
        
        # 等待中断
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\n\n正在停止服务...")
            process.terminate()
            print("✅ 服务已停止")
            
    except FileNotFoundError:
        print("❌ 找不到SSH命令")
        print("   请确保SSH客户端已安装")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        print()
        print("请尝试手动运行：")
        print("   ssh -R 80:localhost:5001 serveo.net")

if __name__ == '__main__':
    try:
        start_serveo()
    except KeyboardInterrupt:
        print("\n\n服务已停止")
        sys.exit(0)

