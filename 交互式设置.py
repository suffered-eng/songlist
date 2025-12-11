#!/usr/bin/env python3
"""
交互式设置ngrok authtoken
"""
import subprocess
import os
import sys

def main():
    print("=" * 60)
    print("  ngrok authtoken 设置向导")
    print("=" * 60)
    print()
    print("步骤1：注册ngrok账号")
    print("  - 我已经为你打开了注册页面")
    print("  - 如果没有自动打开，请访问：https://dashboard.ngrok.com/signup")
    print("  - 可以用GitHub账号快速注册（推荐）")
    print()
    input("注册完成后，按回车继续...")
    print()
    
    print("步骤2：获取authtoken")
    print("  - 登录后访问：https://dashboard.ngrok.com/get-started/your-authtoken")
    print("  - 你会看到一个类似这样的token：2abc123def456ghi789jkl012mno345pqr678")
    print()
    
    # 尝试打开authtoken页面
    try:
        import webbrowser
        webbrowser.open("https://dashboard.ngrok.com/get-started/your-authtoken")
        print("  ✅ 已为你打开authtoken页面")
    except:
        print("  ⚠️  请手动打开：https://dashboard.ngrok.com/get-started/your-authtoken")
    
    print()
    authtoken = input("请粘贴你的authtoken: ").strip()
    
    if not authtoken:
        print("\n❌ 未输入authtoken，设置取消")
        return
    
    print()
    print("正在设置authtoken...")
    
    # 获取ngrok路径
    ngrok_path = os.path.join(os.path.dirname(__file__), 'ngrok')
    if not os.path.exists(ngrok_path):
        print(f"❌ 找不到ngrok文件：{ngrok_path}")
        return
    
    try:
        # 设置authtoken
        result = subprocess.run(
            [ngrok_path, 'config', 'add-authtoken', authtoken],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ authtoken 设置成功！")
            print()
            print("=" * 60)
            print("设置完成！现在可以启动公网访问了：")
            print("   python3 启动公网访问.py")
            print("=" * 60)
        else:
            print("❌ 设置失败")
            if result.stderr:
                print(f"错误信息：{result.stderr}")
            print()
            print("请尝试手动运行：")
            print(f"  ./ngrok config add-authtoken {authtoken}")
    except Exception as e:
        print(f"❌ 设置过程中出错：{e}")
        print()
        print("请尝试手动运行：")
        print(f"  ./ngrok config add-authtoken {authtoken}")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n设置已取消")
        sys.exit(0)

