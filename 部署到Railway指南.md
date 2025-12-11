# 🚀 部署到Railway云平台指南

## 📋 Railway简介

Railway是一个简单易用的云平台，提供：
- ✅ 免费额度（每月$5，足够使用）
- ✅ 自动部署
- ✅ 永久域名（无警告页面）
- ✅ 简单易用

---

## 🎯 部署步骤（10分钟完成）

### 步骤1：注册Railway账号

1. **访问Railway官网**
   - 打开：https://railway.app
   - 点击 "Start a New Project"

2. **选择登录方式**
   - 推荐：使用GitHub账号登录（最简单）
   - 或使用邮箱注册

3. **完成注册**
   - 如果使用GitHub，授权即可
   - 如果使用邮箱，验证邮箱后登录

---

### 步骤2：创建新项目

1. **登录后，点击 "New Project"**

2. **选择 "Deploy from GitHub repo"**
   - 如果没有连接GitHub，先连接GitHub账号

3. **选择仓库**
   - 如果还没有GitHub仓库，先创建（见步骤3）
   - 或选择 "Empty Project" 然后手动部署

---

### 步骤3：准备GitHub仓库（如果还没有）

**选项A：使用GitHub Desktop（最简单）**

1. 下载GitHub Desktop：https://desktop.github.com
2. 登录GitHub账号
3. 创建新仓库
4. 将项目文件夹添加到仓库
5. 提交并推送

**选项B：使用命令行**

```bash
cd '/Users/ericwong/Desktop/王乐天论文附件/pythonProject_副本2'

# 初始化Git仓库
git init

# 添加文件
git add .

# 提交
git commit -m "Initial commit: 歌曲管理系统"

# 在GitHub上创建新仓库，然后：
git remote add origin https://github.com/你的用户名/仓库名.git
git branch -M main
git push -u origin main
```

---

### 步骤4：在Railway中部署

1. **选择你的GitHub仓库**

2. **Railway会自动检测Flask应用**
   - 会自动识别 `requirements.txt`
   - 会自动识别 `Procfile`

3. **等待部署完成**
   - 通常需要2-5分钟
   - 可以在Railway的日志中查看进度

4. **获取域名**
   - 部署完成后，Railway会自动生成一个域名
   - 格式：`你的项目名.up.railway.app`
   - 这个域名可以直接访问，**无警告页面！**

---

### 步骤5：配置环境变量（可选）

如果需要修改管理员密码，可以在Railway中设置环境变量：

1. 在Railway项目页面，点击 "Variables"
2. 添加环境变量（如果需要）

---

## 📝 已准备的文件

我已经为你创建了部署所需的文件：

- ✅ `requirements.txt` - Python依赖
- ✅ `Procfile` - 启动命令
- ✅ `runtime.txt` - Python版本
- ✅ `.gitignore` - Git忽略文件
- ✅ `song_manager.py` - 已修改支持Railway的端口配置

---

## 🎯 快速开始

### 最简单的方式：

1. **访问Railway**：https://railway.app
2. **使用GitHub登录**
3. **点击 "New Project" → "Deploy from GitHub repo"**
4. **选择你的仓库**（如果没有，先创建GitHub仓库）
5. **等待部署完成**
6. **复制生成的域名**

---

## 💡 提示

- Railway会自动检测Flask应用
- 部署后会自动生成域名
- 域名格式：`项目名.up.railway.app`
- **完全免费，无警告页面！**

---

## 🔄 更新代码

部署后，如果需要更新：

1. 修改代码
2. 提交到GitHub：
   ```bash
   git add .
   git commit -m "更新说明"
   git push
   ```
3. Railway会自动重新部署

---

## 📞 需要帮助？

如果遇到问题：
1. 查看Railway的日志（在项目页面）
2. 检查 `requirements.txt` 是否正确
3. 确保 `Procfile` 存在

---

## 🎉 完成后的优势

- ✅ 永久域名（不会变化）
- ✅ 无警告页面（直接访问）
- ✅ 自动部署（推送代码自动更新）
- ✅ 免费使用

