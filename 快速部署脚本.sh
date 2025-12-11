#!/bin/bash
# 快速部署到Railway的准备工作

cd "$(dirname "$0")"

echo "=========================================="
echo "  准备部署到Railway"
echo "=========================================="
echo ""

# 检查是否是Git仓库
if [ ! -d ".git" ]; then
    echo "初始化Git仓库..."
    git init
    echo "✅ Git仓库已初始化"
fi

# 检查是否有远程仓库
REMOTE=$(git remote -v 2>/dev/null | head -1)
if [ -z "$REMOTE" ]; then
    echo ""
    echo "⚠️  还没有GitHub远程仓库"
    echo ""
    echo "请按以下步骤操作："
    echo ""
    echo "1. 访问 https://github.com/new"
    echo "2. 创建新仓库（例如：song-manager）"
    echo "3. 不要初始化README、.gitignore或license"
    echo "4. 创建后，复制仓库的HTTPS地址"
    echo ""
    echo "然后运行："
    echo "   git remote add origin https://github.com/你的用户名/仓库名.git"
    echo "   git add ."
    echo "   git commit -m 'Initial commit'"
    echo "   git branch -M main"
    echo "   git push -u origin main"
    echo ""
else
    echo "✅ 已找到远程仓库："
    echo "   $REMOTE"
    echo ""
    echo "准备提交代码..."
    git add .
    git status
    echo ""
    read -p "是否提交并推送到GitHub? (y/n): " confirm
    if [ "$confirm" = "y" ]; then
        git commit -m "准备部署到Railway"
        git push
        echo ""
        echo "✅ 代码已推送到GitHub"
        echo ""
        echo "现在可以："
        echo "1. 访问 https://railway.app"
        echo "2. 登录并创建新项目"
        echo "3. 选择你的GitHub仓库"
        echo "4. Railway会自动部署"
    fi
fi

echo ""
echo "=========================================="

