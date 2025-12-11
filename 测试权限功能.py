#!/usr/bin/env python3
"""
测试权限控制功能
"""
import requests
import sys

BASE_URL = "http://localhost:5001"

def test_unauthorized_access():
    """测试未登录状态"""
    print("=" * 60)
    print("测试1: 未登录状态")
    print("=" * 60)
    
    response = requests.get(BASE_URL)
    content = response.text
    
    checks = [
        ("管理员登录", "显示'管理员登录'按钮"),
        ("添加新歌", "不显示'添加新歌'按钮", False),
        ("操作", "不显示'操作'列", False),
    ]
    
    for check, desc, should_exist in [(c[0], c[1], c[2] if len(c) > 2 else True) for c in checks]:
        found = check in content
        if found == should_exist:
            print(f"✅ {desc}")
        else:
            print(f"❌ {desc} - 期望: {should_exist}, 实际: {found}")
    
    print()

def test_login():
    """测试登录功能"""
    print("=" * 60)
    print("测试2: 登录功能")
    print("=" * 60)
    
    session = requests.Session()
    
    # 测试错误密码
    print("测试错误密码...")
    response = session.post(f"{BASE_URL}/login", data={"password": "wrong"})
    if "密码错误" in response.text:
        print("✅ 错误密码被正确拒绝")
    else:
        print("❌ 错误密码处理异常")
    
    # 测试正确密码
    print("测试正确密码...")
    response = session.post(f"{BASE_URL}/login", data={"password": "admin123"})
    if response.status_code == 200 and "管理员" in response.text:
        print("✅ 登录成功")
        return session
    else:
        print(f"❌ 登录失败 - 状态码: {response.status_code}")
        return None

def test_authorized_access(session):
    """测试登录后的访问"""
    if not session:
        print("跳过测试（登录失败）")
        return
    
    print("=" * 60)
    print("测试3: 登录后的访问权限")
    print("=" * 60)
    
    response = session.get(BASE_URL)
    content = response.text
    
    checks = [
        ("添加新歌", "显示'添加新歌'按钮"),
        ("操作", "显示'操作'列"),
        ("管理员", "显示管理员标识"),
    ]
    
    for check, desc in checks:
        if check in content:
            print(f"✅ {desc}")
        else:
            print(f"❌ {desc}")
    
    # 测试访问添加页面
    print("\n测试访问添加页面...")
    response = session.get(f"{BASE_URL}/add")
    if response.status_code == 200 and "添加" in response.text:
        print("✅ 可以访问添加页面")
    else:
        print(f"❌ 无法访问添加页面 - 状态码: {response.status_code}")
    
    print()

def test_logout(session):
    """测试退出登录"""
    if not session:
        print("跳过测试（登录失败）")
        return
    
    print("=" * 60)
    print("测试4: 退出登录")
    print("=" * 60)
    
    response = session.get(f"{BASE_URL}/logout")
    response = session.get(BASE_URL)
    content = response.text
    
    if "管理员登录" in content and "添加新歌" not in content:
        print("✅ 退出登录成功，编辑功能被隐藏")
    else:
        print("❌ 退出登录功能异常")
    
    print()

def main():
    print("\n" + "=" * 60)
    print("  权限控制功能测试")
    print("=" * 60 + "\n")
    
    try:
        test_unauthorized_access()
        session = test_login()
        test_authorized_access(session)
        test_logout(session)
        
        print("=" * 60)
        print("测试完成！")
        print("=" * 60)
        print("\n💡 提示：")
        print("   - 建议在浏览器中手动测试以确保最佳体验")
        print("   - 访问: http://localhost:5001")
        print("   - 密码: admin123")
        print()
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器")
        print("   请确保Flask应用正在运行: python3 song_manager.py")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()

