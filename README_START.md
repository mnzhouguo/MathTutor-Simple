# 🚀 快速启动指南

## 📋 项目结构

```
MathTutor-Simple/
├── start_backend.py      # 启动后端服务
├── start_frontend.py     # 启动前端服务
├── start_all.py         # 同时启动前后端服务
├── stop_services.py     # 停止所有服务
├── backend/             # Flask后端API
├── vue-app/             # Vue 3前端应用
├── utils/               # 工具类
├── config.py            # 配置文件
└── requirements.txt     # Python依赖
```

## 🎯 启动方式

### 方式一：一键启动（推荐）
```bash
python start_all.py
```
*自动安装依赖并启动前后端服务*

### 方式二：分别启动

1. **启动后端**：
   ```bash
   python start_backend.py
   ```

2. **启动前端**（新终端）：
   ```bash
   python start_frontend.py
   ```

### 方式三：传统启动

1. **后端**：
   ```bash
   cd backend
   python main.py
   ```

2. **前端**：
   ```bash
   cd vue-app
   npm install
   npm run dev
   ```

## 🛑 停止服务

### 方式一：使用停止脚本（推荐）
```bash
python stop_services.py
```

### 方式二：手动停止

**在运行服务的终端中按 `Ctrl+C`**

**或手动终止进程**：
- Windows: 任务管理器中结束 `python.exe` 和 `node.exe` 进程
- Linux/Mac: `kill -9 $(lsof -ti:5000 5173)`

## 🌐 访问地址

- **前端应用**: http://localhost:5173
- **后端API**: http://localhost:5000
- **API文档**: http://localhost:5000

## 📱 功能特性

- 📷 图片OCR识别
- 🔄 实时流式输出
- 📱 响应式设计
- 💾 历史记录管理
- ⚡ 快速响应

## ⚠️ 注意事项

1. 确保已安装Python 3.7+和Node.js
2. 首次运行会自动安装依赖
3. 确保MySQL数据库已启动并配置正确
4. 按Ctrl+C停止服务

## 🔧 环境配置

复制 `.env.example` 为 `.env` 并配置：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=math_tutor

# 百度OCR配置
BAIDU_OCR_APP_ID=your_app_id
BAIDU_OCR_API_KEY=your_api_key
BAIDU_OCR_SECRET_KEY=your_secret_key
```