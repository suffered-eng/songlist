#!/usr/bin/env python3
"""
生成网站访问二维码
"""
import qrcode
import os
from PIL import Image

def generate_qrcode(url, output_file='网站二维码.png'):
    """生成二维码"""
    # 创建二维码实例
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # 添加数据
    qr.add_data(url)
    qr.make(fit=True)
    
    # 创建二维码图片
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 保存图片
    img.save(output_file)
    print(f"✅ 二维码已生成：{output_file}")
    
    # 尝试打开图片
    try:
        img.show()
    except:
        pass
    
    return output_file

if __name__ == '__main__':
    import sys
    
    # 获取公网地址
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        # 尝试从文件读取
        try:
            with open('/tmp/public_url.txt', 'r') as f:
                url = f.read().strip()
        except:
            url = input("请输入网站地址: ").strip()
    
    if not url:
        print("❌ 未提供网站地址")
        sys.exit(1)
    
    print("=" * 60)
    print("  生成网站访问二维码")
    print("=" * 60)
    print()
    print(f"网站地址: {url}")
    print()
    
    output_file = generate_qrcode(url)
    
    print()
    print("=" * 60)
    print("✅ 二维码生成完成！")
    print("=" * 60)
    print()
    print(f"📱 二维码文件: {os.path.abspath(output_file)}")
    print()
    print("💡 提示：")
    print("   - 可以将二维码图片分享给朋友")
    print("   - 他们用手机扫描即可访问网站")
    print("   - 也可以打印出来使用")
    print()

