#!/bin/bash
# 快速设置ngrok authtoken

echo "=========================================="
echo "  ngrok authtoken 设置向导"
echo "=========================================="
echo ""
echo "步骤1：注册ngrok账号（如果还没有）"
echo "  访问：https://dashboard.ngrok.com/signup"
echo "  可以用GitHub账号快速注册"
echo ""
echo "步骤2：获取authtoken"
echo "  登录后访问：https://dashboard.ngrok.com/get-started/your-authtoken"
echo "  复制你的authtoken"
echo ""
read -p "请输入你的ngrok authtoken: " authtoken

if [ ! -z "$authtoken" ]; then
    cd "$(dirname "$0")"
    ./ngrok config add-authtoken "$authtoken"
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ authtoken 设置成功！"
        echo ""
        echo "现在可以运行：python3 启动公网访问.py"
    else
        echo ""
        echo "❌ 设置失败，请检查authtoken是否正确"
    fi
else
    echo "❌ 未输入authtoken"
fi

