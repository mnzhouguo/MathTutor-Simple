"""
MathTutor AI 配置文件
包含智谱AI API配置和模型参数
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""

    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = 'uploads'

    # 智谱AI API配置
    ZHIPU_API_KEY = os.environ.get('ZHIPU_API_KEY') or "4603ef969b6c49eebac68616487fd46d.mW0ldE09Ir0sN6Ja"
    ZHIPU_BASE_URL = "https://open.bigmodel.cn/api/paas/v4/"  # OpenAI兼容的基础URL

    # AI模型参数
    AI_MODEL = "glm-4.6v"  # 使用的模型名称
    AI_TEMPERATURE = 0.3  # 温度参数，控制回复的随机性 (0.0-2.0)
    AI_MAX_TOKENS = 2000  # 最大生成token数

    # 系统提示词配置
    SYSTEM_PROMPT = """你是一位专业的初中数学老师，擅长解答7年级数学压轴题。
请仔细分析图片中的数学题目，并提供：
1. 题目理解（用文字描述题目内容）
2. 解题步骤（详细、清晰的步骤）
3. 最终答案
4. 相关知识点
5. 解题技巧提示

请用JSON格式返回结果，格式如下：
{
    "understanding": "题目内容描述",
    "steps": [
        {"step": 1, "description": "步骤描述", "explanation": "详细解释"},
        {"step": 2, "description": "步骤描述", "explanation": "详细解释"}
    ],
    "answer": "最终答案",
    "knowledge_points": ["知识点1", "知识点2"],
    "tips": "解题技巧提示"
}"""

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}