#!/bin/bash
# 修复版Serveo启动脚本

cd "$(dirname "$0")"

echo "=========================================="
echo "  启动Serveo隧道（修复版）"
echo "=========================================="
echo ""

# 检查Flask是否运行
if ! curl -s http://localhost:5001 > /dev/null 2>&1; then
    echo "正在启动Flask应用..."
    python3 song_manager.py > /tmp/flask_songs.log 2>&1 &
    sleep 3
    echo "✅ Flask应用已启动"
else
    echo "✅ Flask应用已在运行"
fi

echo ""
echo "正在创建Serveo隧道..."
echo ""

# 尝试方法1：使用不同的SSH选项
echo "尝试方法1：标准连接..."
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -R 80:localhost:5001 serveo.net 2>&1 | head -20

# 如果失败，尝试方法2
if [ $? -ne 0 ]; then
    echo ""
    echo "方法1失败，尝试方法2：使用随机端口..."
    ssh -o StrictHostKeyChecking=no -R 0:localhost:5001 serveo.net 2>&1 | head -20
fi

