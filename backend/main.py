import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from flask import Flask
from flask_cors import CORS
from controllers.ocr_controller import OcrController
from controllers.knowledge_controller import KnowledgeController


def create_app():
    """创建Flask应用实例"""
    # 获取uploads目录的绝对路径
    uploads_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'uploads')

    app = Flask(__name__, static_folder=None)  # 禁用默认静态文件服务

    # 配置CORS
    CORS(app)

    # 配置安全策略头，允许eval和其他必要的JavaScript功能
    @app.after_request
    def after_request(response):
        # 设置宽松的内容安全策略
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-eval' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'"
        # 设置其他安全策略头
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        return response

    # 加载配置
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app_config.py')
    app.config.from_pyfile(config_path)

    # 确保上传目录存在
    upload_folder = app.config.get('UPLOAD_FOLDER', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)

    # 初始化控制器
    ocr_controller = OcrController(app)
    knowledge_controller = KnowledgeController(app)

    # 添加静态文件服务
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        from flask import send_from_directory
        return send_from_directory(uploads_path, filename)

    return app


def main():
    """主函数"""
    app = create_app()

    # 打印启动信息
    print("🚀 OCR应用 服务启动中...")
    print("📖 API文档:")
    print("   主页: http://localhost:5000/")
    print("   健康检查: http://localhost:5000/api/health")
    print("   OCR识别: POST http://localhost:5000/api/solve")
    print("   历史记录: GET http://localhost:5000/api/history")
    print("   图片文件: GET http://localhost:5000/uploads/<filename>")

    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n✅ 正在关闭服务...")
        print("👋 服务已关闭")


if __name__ == '__main__':
    main()