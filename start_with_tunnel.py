#!/usr/bin/env python3
"""
启动歌曲管理系统并创建公网访问链接
"""
from pyngrok import ngrok
import threading
import time
import webbrowser
from song_manager import app, init_db

def start_app():
    """启动Flask应用"""
    init_db()
    app.run(debug=False, host='0.0.0.0', port=5001, use_reloader=False)

if __name__ == '__main__':
    print("=" * 60)
    print("正在启动歌曲管理系统...")
    print("=" * 60)
    
    # 初始化数据库
    init_db()
    
    # 创建ngrok隧道（需要先设置authtoken）
    try:
        # 注意：首次使用需要设置authtoken
        # 获取方式：1. 访问 https://dashboard.ngrok.com/get-started/your-authtoken
        # 2. 运行：ngrok config add-authtoken YOUR_TOKEN
        # 或者在这里设置：
        # ngrok.set_auth_token("YOUR_NGROK_AUTHTOKEN")
        
        print("\n正在创建公网访问链接...")
        public_url = ngrok.connect(5001)
        
        print("\n" + "=" * 60)
        print("✅ 应用启动成功！")
        print("=" * 60)
        print(f"\n🌐 本地访问地址: http://localhost:5001")
        print(f"🌍 公网访问地址: {public_url}")
        print("\n💡 提示：将公网地址分享给朋友，他们就可以访问你的网站了！")
        print("\n⚠️  注意：")
        print("   1. 关闭此窗口将停止服务")
        print("   2. 免费版ngrok链接会在重启后变化")
        print("   3. 如需固定域名，请注册ngrok账号并设置authtoken")
        print("\n" + "=" * 60)
        
        # 自动打开浏览器
        try:
            webbrowser.open(str(public_url))
        except:
            pass
        
    except Exception as e:
        print(f"\n⚠️  无法创建公网链接: {e}")
        print("\n提示：")
        print("1. 首次使用需要设置ngrok authtoken")
        print("2. 访问 https://dashboard.ngrok.com/get-started/your-authtoken 获取token")
        print("3. 运行命令：ngrok config add-authtoken YOUR_TOKEN")
        print("\n现在仅提供本地访问：http://localhost:5001")
        print("=" * 60)
    
    # 启动Flask应用
    start_app()

