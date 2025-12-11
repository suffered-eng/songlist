# 🚀 部署到Render云平台指南

## 📋 Render简介

Render是另一个优秀的免费云平台：
- ✅ 免费方案可用
- ✅ 简单易用
- ✅ 永久域名
- ✅ 无警告页面

---

## 🎯 部署步骤

### 步骤1：注册Render账号

1. **访问Render官网**
   - 打开：https://render.com
   - 点击 "Get Started for Free"

2. **选择登录方式**
   - 推荐：使用GitHub账号登录
   - 或使用邮箱注册

---

### 步骤2：创建Web Service

1. **登录后，点击 "New +" → "Web Service"**

2. **连接GitHub仓库**
   - 如果没有GitHub仓库，先创建（见Railway指南的步骤3）
   - 选择你的仓库

3. **配置服务**
   - **Name**: 你的项目名称（如：song-manager）
   - **Region**: 选择离你最近的（如：Singapore）
   - **Branch**: main
   - **Root Directory**: 留空
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python song_manager.py`

4. **点击 "Create Web Service"**

5. **等待部署完成**（通常5-10分钟）

6. **获取域名**
   - 部署完成后，Render会生成域名
   - 格式：`你的项目名.onrender.com`
   - **无警告页面，直接访问！**

---

## 📝 注意事项

- Render免费版在15分钟无活动后会休眠
- 首次访问可能需要等待几秒唤醒服务
- 如需保持活跃，考虑升级到付费版

---

## 🎯 推荐

**Railway vs Render：**

| 特性 | Railway | Render |
|------|---------|--------|
| 免费额度 | $5/月 | 有限 |
| 休眠 | 无 | 15分钟无活动后休眠 |
| 易用性 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 推荐度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

**建议：优先使用Railway**（更简单，无休眠问题）

