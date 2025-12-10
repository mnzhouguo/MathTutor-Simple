# MathTutor AI - 简化版

一个简洁的数学题目AI解析工具，支持上传图片并调用智谱AI进行智能解题。

## 功能特点

- 📷 支持图片上传（拖拽或点击）
- 🔍 调用智谱AI进行图像识别和解题
- 📝 提供详细的解题步骤
- 💡 包含知识点总结和技巧提示
- 🎨 简洁美观的界面

## 快速开始

### 1. 安装依赖

```bash
cd MathTutor-Simple
pip install -r requirements.txt
```

### 2. 配置API密钥

编辑 `app.py` 文件，将 `your_zhipu_api_key_here` 替换为你的智谱API Key：

```python
ZHIPU_API_KEY = "你的智谱API密钥"
```

### 3. 运行应用

```bash
python app.py
```

### 4. 访问应用

打开浏览器访问：http://localhost:5000

## 使用方法

1. 点击上传区域或拖拽图片文件
2. 可选：在文本框中补充图片中的文字
3. 点击"开始解题"按钮
4. 等待AI分析并查看结果

## 项目结构

```
MathTutor-Simple/
├── app.py              # Flask后端主文件
├── requirements.txt    # Python依赖
├── templates/
│   └── index.html     # 前端页面
├── uploads/           # 图片上传目录（自动创建）
└── README.md          # 说明文档
```

## API说明

### POST /api/solve

上传图片并获取解题结果

**参数：**
- `image` (file): 图片文件
- `text` (optional): 补充文字

**响应：**
```json
{
    "understanding": "题目理解",
    "steps": [
        {
            "step": 1,
            "description": "步骤描述",
            "explanation": "详细解释"
        }
    ],
    "answer": "最终答案",
    "knowledge_points": ["知识点1", "知识点2"],
    "tips": "解题技巧"
}
```

## 注意事项

1. 需要有效的智谱API Key
2. 支持的图片格式：JPG、PNG
3. 图片大小限制：16MB
4. 建议上传清晰、完整的题目图片

## 获取智谱API Key

1. 访问 [智谱AI开放平台](https://open.bigmodel.cn/)
2. 注册并登录账号
3. 创建应用获取API Key
4. 将API Key配置到应用中

## 许可证

MIT License