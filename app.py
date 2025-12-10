from flask import Flask, request, jsonify, render_template, Response
from flask_cors import CORS
import os
import json
import time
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

# 测试API连接
print("正在测试智谱AI API连接...")
if not zhipu_client.test_connection():
    print("⚠️ 警告: 无法连接到智谱AI API，请检查网络连接和API密钥")
else:
    print("✅ 智谱AI API连接成功")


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

        # 调用智谱AI，使用文件路径直接调用
        result = zhipu_client.solve_math_problem_from_file(filepath, problem_text)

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

@app.route('/api/solve-stream', methods=['POST'])
def solve_problem_stream():
    """流式解题API端点"""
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

        def generate():
            try:
                # 发送开始信号
                yield f"data: {json.dumps({'type': 'start', 'message': '开始分析题目...'})}\n\n"

                # 调用流式智谱AI
                for chunk in zhipu_client.solve_math_problem_stream_from_file(filepath, problem_text):
                    yield f"data: {json.dumps(chunk)}\n\n"

                # 发送结束信号
                yield f"data: {json.dumps({'type': 'end', 'message': '解题完成'})}\n\n"

            except Exception as e:
                yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"

            finally:
                # 删除临时文件
                try:
                    os.remove(filepath)
                except:
                    pass

        return Response(generate(), mimetype='text/event-stream')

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