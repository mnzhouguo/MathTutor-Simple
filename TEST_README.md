# 智谱AI API测试指南

## 测试文件说明

### 1. 简单测试 (`simple_test.py`)
基于您提供的代码示例创建的测试脚本，包含：
- 基础文本对话测试
- 图片分析测试（使用您提供的原始代码）

### 2. 完整测试 (`test_zhipu_api.py`)
更全面的测试脚本，包含：
- 文本对话测试
- 流式对话测试
- 图片分析测试
- 带thinking功能的测试
- OpenAI兼容客户端测试

## 运行测试

### 前置条件
1. 确保已安装Python 3.7+
2. 安装智谱AI官方SDK：
   ```bash
   pip install zhipuai
   ```

### 运行方法

#### 方法1: 使用命令行
```bash
# 进入项目目录
cd "c:\Users\mnzho\WPSDrive\232046613\WPS云盘\01_周果\11-AI\实战项目\PhoneAgent\MathTutor-Simple"

# 运行简单测试
python simple_test.py

# 或运行完整测试
python test_zhipu_api.py
```

#### 方法2: 如果Python不在系统路径
1. 找到Python安装路径（通常在 `C:\PythonXX\python.exe`）
2. 使用完整路径运行：
   ```bash
   C:\Python39\python.exe simple_test.py
   ```

#### 方法3: 在Python环境中运行
```python
# 在Python解释器中运行
exec(open('simple_test.py').read())
```

## 测试预期结果

### 成功的测试输出示例
```
🚀 开始简化测试

🧪 测试简单文本对话
------------------------------
✅ 文本对话成功: 你好！我是智谱AI训练的GLM大语言模型...

🧪 测试原始代码示例
------------------------------
🔑 API Key: 4603ef969b6c49eebac6...
✅ 客户端创建成功

📸 开始图片分析测试...
🌊 流式响应:
[思考] 正在分析图片...
[回答] 这是一张包含...

✅ 测试完成!
思考内容长度: 150 字符
回答内容长度: 200 字符

🎉 所有测试通过！
```

## 故障排除

### 常见错误及解决方案

#### 1. ImportError: No module named 'zai'
**解决方案**: 安装正确的包
```bash
pip install zhipuai
```

#### 2. API密钥错误
**错误信息**: `Authentication failed`
**解决方案**:
- 检查 `config.py` 中的 `ZHIPU_API_KEY` 配置
- 确保API密钥有效且未过期

#### 3. 模型不存在
**错误信息**: `Model not found`
**解决方案**:
- 确认模型名称是否正确（如 `glm-4.6v`）
- 检查您的API是否支持该模型

#### 4. 网络连接问题
**错误信息**: `Connection error`
**解决方案**:
- 检查网络连接
- 确认防火墙设置
- 检查代理设置

## 测试结果解读

- ✅ **通过**: API连接和功能正常
- ❌ **失败**: 存在配置或网络问题
- ⚠️ **警告**: 部分功能可能不支持

## 下一步

如果测试通过，您可以选择：
1. 继续使用现有的OpenAI兼容客户端
2. 改用官方智谱AI客户端（推荐）
3. 将官方客户端集成到您的Flask应用中

## 支持的模型

根据配置，当前支持的模型包括：
- `glm-4.6v` (视觉模型，支持图片分析)
- `glm-4` (通用大语言模型)
- `glm-4-flash` (快速响应模型)

## 联系支持

如遇到问题，请检查：
1. 智谱AI官方文档: https://open.bigmodel.cn/
2. API密钥状态
3. 网络连接状态
4. Python和依赖包版本