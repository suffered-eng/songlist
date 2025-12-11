#!/bin/bash
# 快速启动歌曲管理系统并创建公网访问链接

echo "=========================================="
echo "  歌曲管理系统 - 公网访问启动脚本"
echo "=========================================="
echo ""

# 检查ngrok是否已配置authtoken
if [ ! -f ~/.ngrok2/ngrok.yml ]; then
    echo "⚠️  首次使用需要设置ngrok authtoken"
    echo ""
    echo "请按以下步骤操作："
    echo "1. 访问 https://dashboard.ngrok.com/signup 注册账号（免费）"
    echo "2. 登录后访问 https://dashboard.ngrok.com/get-started/your-authtoken"
    echo "3. 复制你的 authtoken"
    echo ""
    read -p "请输入你的 ngrok authtoken: " authtoken
    if [ ! -z "$authtoken" ]; then
        ./ngrok config add-authtoken "$authtoken"
        echo "✅ authtoken 设置成功！"
    else
        echo "❌ 未输入 authtoken，将使用临时链接（可能不稳定）"
    fi
    echo ""
fi

# 启动Flask应用（后台运行）
echo "正在启动Flask应用..."
python3 song_manager.py > /dev/null 2>&1 &
FLASK_PID=$!
sleep 2

# 启动ngrok隧道
echo "正在创建公网访问链接..."
./ngrok http 5001 > /dev/null 2>&1 &
NGROK_PID=$!
sleep 3

# 获取公网地址
PUBLIC_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"https://[^"]*' | head -1 | cut -d'"' -f4)

if [ ! -z "$PUBLIC_URL" ]; then
    echo ""
    echo "=========================================="
    echo "✅ 启动成功！"
    echo "=========================================="
    echo ""
    echo "🌐 本地访问: http://localhost:5001"
    echo "🌍 公网访问: $PUBLIC_URL"
    echo ""
    echo "💡 将公网地址分享给朋友即可访问！"
    echo ""
    echo "按 Ctrl+C 停止服务"
    echo "=========================================="
    echo ""
    
    # 尝试打开浏览器
    open "$PUBLIC_URL" 2>/dev/null || echo "请在浏览器中打开: $PUBLIC_URL"
    
    # 等待用户中断
    trap "kill $FLASK_PID $NGROK_PID 2>/dev/null; exit" INT TERM
    wait
else
    echo "❌ 无法获取公网地址，请检查ngrok配置"
    kill $FLASK_PID 2>/dev/null
    exit 1
fi

