"""
OCR应用配置文件
包含百度OCR API和数据库配置
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """应用配置类"""

    # Flask配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ocr-secret-key-2024'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    # 使用绝对路径确保上传目录正确
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'uploads')

    # 百度OCR API配置
    BAIDU_API_KEY = os.environ.get('BAIDU_API_KEY') or "yuKIK2DC61nyyRCDVXwSMKuJ"
    BAIDU_SECRET_KEY = os.environ.get('BAIDU_SECRET_KEY') or "t2uybCmT8pUeLdMFyeXJsULjnw6VYg5l"

    # MySQL数据库配置
    DB_HOST = os.environ.get('DB_HOST') or 'rm-bp1hxh7kia75xb57j1o.mysql.rds.aliyuncs.com'
    DB_PORT = os.environ.get('DB_PORT') or 3306
    DB_USER = os.environ.get('DB_USER') or 'zgroot'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'n1bTDx2Qici-5srBcZNm5Q'
    DB_NAME = os.environ.get('DB_NAME') or 'math_db'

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