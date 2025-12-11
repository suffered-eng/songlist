#!/bin/bash
# 使用serveo创建无警告页面的公网访问（最简单的方法）

echo "=========================================="
echo "  启动无警告页面的公网访问 (Serveo)"
echo "=========================================="
echo ""

# 检查Flask是否运行
if ! curl -s http://localhost:5001 > /dev/null; then
    echo "正在启动Flask应用..."
    python3 song_manager.py > /dev/null 2>&1 &
    FLASK_PID=$!
    sleep 3
    echo "✅ Flask应用已启动 (PID: $FLASK_PID)"
else
    echo "✅ Flask应用已在运行"
fi

echo ""
echo "正在创建SSH隧道（无需安装额外软件）..."
echo ""

# 使用serveo创建隧道
# serveo是一个免费的SSH隧道服务，无需注册
ssh -R 80:localhost:5001 serveo.net 2>&1 | while IFS= read -r line; do
    echo "$line"
    # 提取公网地址
    if echo "$line" | grep -q "Forwarding"; then
        PUBLIC_URL=$(echo "$line" | grep -oP 'https://[^\s]+')
        if [ ! -z "$PUBLIC_URL" ]; then
            echo ""
            echo "=========================================="
            echo "✅ 公网访问地址："
            echo "   $PUBLIC_URL"
            echo ""
            echo "💡 这个地址可以直接访问，无需点击警告页面！"
            echo "=========================================="
            echo ""
            echo "$PUBLIC_URL" > /tmp/serveo_url.txt
        fi
    fi
done

