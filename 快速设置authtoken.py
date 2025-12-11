#!/usr/bin/env python3
"""
快速设置ngrok authtoken
用法：python3 快速设置authtoken.py YOUR_AUTHTOKEN
"""
import subprocess
import os
import sys

def set_authtoken(authtoken):
    """设置ngrok authtoken"""
    ngrok_path = os.path.join(os.path.dirname(__file__), 'ngrok')
    
    if not os.path.exists(ngrok_path):
        print(f"❌ 找不到ngrok文件：{ngrok_path}")
        return False
    
    try:
        result = subprocess.run(
            [ngrok_path, 'config', 'add-authtoken', authtoken],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ authtoken 设置成功！")
            return True
        else:
            print("❌ 设置失败")
            if result.stderr:
                print(f"错误：{result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 设置过程中出错：{e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("  ngrok authtoken 快速设置")
    print("=" * 60)
    print()
    
    if len(sys.argv) > 1:
        authtoken = sys.argv[1]
    else:
        print("请按以下步骤操作：")
        print()
        print("1. 访问 https://dashboard.ngrok.com/signup 注册账号（免费）")
        print("   可以用GitHub账号快速注册")
        print()
        print("2. 登录后访问：https://dashboard.ngrok.com/get-started/your-authtoken")
        print("   复制你的authtoken")
        print()
        print("3. 运行此脚本并传入authtoken：")
        print("   python3 快速设置authtoken.py YOUR_AUTHTOKEN")
        print()
        print("或者直接运行：")
        print("   ./设置authtoken.sh")
        print()
        sys.exit(0)
    
    if set_authtoken(authtoken):
        print()
        print("=" * 60)
        print("设置完成！现在可以启动公网访问：")
        print("   python3 启动公网访问.py")
        print("=" * 60)

