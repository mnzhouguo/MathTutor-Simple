# Math Tutor Vue

数学题目AI解析器 - Vue 3 版本

## 项目结构

```
vue-app/
├── src/
│   ├── components/
│   │   ├── UploadSection.vue    # 上传组件
│   │   └── ResultSection.vue    # 结果展示组件
│   ├── assets/
│   │   └── css/
│   │       └── main.css         # 全局样式
│   ├── App.vue                  # 主应用组件
│   └── main.js                  # 应用入口
├── public/
├── index.html                   # HTML模板
├── package.json                 # 项目依赖
└── vite.config.js              # Vite配置
```

## 安装和运行

1. 安装依赖：
```bash
cd vue-app
npm install
```

2. 启动开发服务器：
```bash
npm run dev
```

3. 构建生产版本：
```bash
npm run build
```

## 技术栈

- Vue 3 - 渐进式JavaScript框架
- Vite - 现代前端构建工具
- @vueuse/core - Vue组合式API工具集

## 功能特性

- 📷 支持图片拖拽上传
- 🔄 实时显示AI思考过程（流式输出）
- 📱 响应式设计，支持移动端
- ⚡ 使用Vue 3 Composition API
- 🎨 优雅的动画效果

## API配置

应用通过Vite代理将`/api/*`请求转发到后端服务器（默认为`http://localhost:5000`）。如需修改，请编辑`vite.config.js`中的proxy配置。