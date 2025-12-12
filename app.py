import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import time
from baidu_ocr import BaiduOCRClient
from database import DatabaseManager
from config import Config

app = Flask(__name__)
CORS(app)

# 从配置文件加载配置
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = Config.UPLOAD_FOLDER
app.config['SECRET_KEY'] = Config.SECRET_KEY

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 初始化客户端
baidu_ocr_client = BaiduOCRClient()
db_manager = DatabaseManager()

# 测试API连接
print("正在测试百度OCR API连接...")
if not baidu_ocr_client.test_connection():
    print("⚠️ 警告: 无法连接到百度OCR API，请检查网络连接和API密钥")
else:
    print("✅ 百度OCR API连接成功")

print("正在测试MySQL数据库连接...")
if not db_manager.is_connected():
    print("⚠️ 警告: 无法连接到MySQL数据库，请检查数据库配置")
else:
    print("✅ MySQL数据库连接成功")


@app.route('/')
def index():
    """主页"""
    return jsonify({
        "message": "OCR API Server is running",
        "status": "healthy",
        "endpoints": {
            "solve": "/api/solve - OCR识别接口",
            "history": "/api/history - 历史记录接口",
            "health": "/api/health - 健康检查接口"
        }
    })


@app.route('/api/solve', methods=['POST'])
def solve_problem():
    """OCR识别API端点"""
    print("🔍 [DEBUG] /api/solve 被调用")
    start_time = time.time()

    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({
                "error": "没有上传图片",
                "message": "请选择一张包含文字的图片"
            }), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({
                "error": "没有选择文件",
                "message": "请选择一张图片"
            }), 400

        # 保存文件
        filename = f"ocr_{os.urandom(8).hex()}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 第一步：OCR识别
        print("正在调用百度OCR识别图片...")
        ocr_result = baidu_ocr_client.recognize_image(filepath)
        
        ## debug: 打印OCR结果
        print(ocr_result)

        if 'error' in ocr_result:
            # OCR失败，删除临时文件并返回错误
            try:
                os.remove(filepath)
            except:
                pass
            return jsonify({
                "error": "OCR识别失败",
                "message": ocr_result['error']
            }), 500

        # 提取识别信息
        recognized_text = ""
        words_count = 0
        avg_confidence = 0.0

        # 处理paper_cut_edu API的返回格式
        if 'qus_result' in ocr_result:
            words_list = []
            total_confidence = 0
            confidence_count = 0

            for qus in ocr_result.get('qus_result', []):
                for elem in qus.get('qus_element', []):
                    elem_prob = float(elem.get('elem_probability', 0))
                    if elem_prob > 0:
                        total_confidence += elem_prob
                        confidence_count += 1

                    for word_info in elem.get('elem_word', []):
                        word_text = word_info.get('word', '').strip()
                        if word_text:
                            words_list.append(word_text)

            recognized_text = '\n'.join(words_list) if words_list else ''
            words_count = len(words_list)
            avg_confidence = total_confidence / confidence_count if confidence_count > 0 else 0

        # 第三步：保存OCR结果到数据库
        print("正在保存OCR识别结果...")
        ocr_record_id = db_manager.save_ocr_result(filename, filepath, ocr_result)

        if not ocr_record_id:
            print("警告: OCR结果保存到数据库失败，但继续处理...")

        # 第四步：删除临时文件
        try:
            os.remove(filepath)
        except:
            pass

        # 构建返回结果
        result = {
            "success": True,
            "message": "OCR识别完成",
            "ocr_info": {
                'recognized_text': recognized_text,
                'words_count': words_count,
                'ocr_confidence': avg_confidence,
                'processing_time': round(time.time() - start_time, 2)
            }
        }

        return jsonify(result)

    except Exception as e:
        # 确保删除临时文件
        try:
            if 'filepath' in locals():
                os.remove(filepath)
        except:
            pass

        return jsonify({
            "error": "处理失败",
            "message": str(e)
        }), 500


@app.route('/api/health')
def health_check():
    """健康检查"""
    return jsonify({
        "status": "healthy",
        "message": "OCR API is running"
    })


@app.route('/api/history', methods=['GET'])
def get_history():
    """获取OCR识别历史记录"""
    try:
        # 获取查询参数
        limit = request.args.get('limit', 10, type=int)

        # 限制查询数量，防止查询过多数据
        if limit > 100:
            limit = 100
        elif limit < 1:
            limit = 10

        # 从数据库获取历史记录
        history = db_manager.get_ocr_history(limit)

        # 转换为字典格式
        history_dicts = []
        for record in history:
            history_dicts.append({
                'id': record['id'],
                'filename': record['filename'],
                'recognized_text': record['recognized_text'],
                'confidence_score': float(record['confidence_score']) if record['confidence_score'] else 0,
                'words_count': record['words_count'] if record['words_count'] else 0,
                'created_at': record['created_at'],
                'raw_json': record.get('raw_json', '')
            })

        return jsonify({
            "success": True,
            "data": history_dicts,
            "total": len(history_dicts)
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": "获取历史记录失败",
            "message": str(e)
        }), 500


if __name__ == '__main__':
    print("OCR应用 服务启动中...")
    print("请访问 http://localhost:5000")
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
    except KeyboardInterrupt:
        print("\n正在关闭服务...")
        if db_manager:
            db_manager.close()
        print("服务已关闭")