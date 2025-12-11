#!/bin/bash
# 启动无警告页面的公网访问（使用Serveo）

echo "=========================================="
echo "  启动无警告页面的公网访问"
echo "=========================================="
echo ""

# 检查Flask是否运行
if ! curl -s http://localhost:5001 > /dev/null 2>&1; then
    echo "正在启动Flask应用..."
    cd "$(dirname "$0")"
    python3 song_manager.py > /tmp/flask_songs.log 2>&1 &
    FLASK_PID=$!
    sleep 3
    echo "✅ Flask应用已启动 (PID: $FLASK_PID)"
else
    echo "✅ Flask应用已在运行"
fi

echo ""
echo "正在创建Serveo隧道..."
echo ""
echo "💡 提示："
echo "   - 首次使用可能需要输入 'yes' 确认SSH连接"
echo "   - 公网地址会在下方显示"
echo "   - 按 Ctrl+C 停止服务"
echo ""
echo "=========================================="
echo ""

# 使用serveo创建隧道
ssh -R 80:localhost:5001 serveo.net

