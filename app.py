from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from PIL import Image
from zhipu_client import ZhipuClient
from config import Config

app = Flask(__name__)
CORS(app)

# 从配置文件加载配置
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = Config.UPLOAD_FOLDER
app.config['SECRET_KEY'] = Config.SECRET_KEY

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 初始化智谱AI客户端（使用配置文件中的参数）
zhipu_client = ZhipuClient()


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/solve', methods=['POST'])
def solve_problem():
    """解题API端点"""
    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({
                "error": "没有上传图片",
                "message": "请选择一张包含数学题目的图片"
            }), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({
                "error": "没有选择文件",
                "message": "请选择一张图片"
            }), 400

        # 获取可选的题目文字
        problem_text = request.form.get('text', '')

        # 保存文件
        filename = f"problem_{os.urandom(8).hex()}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 调试断点：检查文件和参数
        breakpoint()  # 调试断点 - 检查文件路径和题目文字

        # 调用智谱AI，使用文件路径直接调用
        result = zhipu_client.solve_math_problem_from_file(filepath, problem_text)

        # 调试断点：检查AI返回结果
        breakpoint()  # 调试断点 - 检查AI返回的结果

        # 删除临时文件
        try:
            os.remove(filepath)
        except:
            pass

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "error": "处理失败",
            "message": str(e)
        }), 500

@app.route('/api/health')
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "message": "MathTutor API is running"
    })

if __name__ == '__main__':
    print("MathTutor AI 服务启动中...")
    print("请访问 http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)