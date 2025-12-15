import os
import uuid
from flask import request, jsonify
from werkzeug.utils import secure_filename
from services.ocr_service import OcrService
from entities.models import ApiResponse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app_config import Config


class OcrController:
    """OCR控制器层"""

    def __init__(self, app):
        self.app = app
        self.ocr_service = OcrService()
        self.config = Config()
        self._register_routes()
        self._initialize_service()

    def _initialize_service(self):
        """初始化OCR服务"""
        if not self.ocr_service.initialize():
            print("⚠️ 警告: OCR服务初始化失败")

    def _register_routes(self):
        """注册API路由"""

        @self.app.route('/')
        def index():
            """主页"""
            return ApiResponse.success_response(
                "OCR API Server is running",
                {
                    "status": "healthy",
                    "endpoints": {
                        "solve": "/api/solve - OCR识别接口",
                        "history": "/api/history - 历史记录接口",
                        "health": "/api/health - 健康检查接口"
                    }
                }
            ).to_dict()

        @self.app.route('/api/health')
        def health_check():
            """健康检查"""
            return ApiResponse.success_response(
                "OCR API is running",
                self.ocr_service.get_statistics()
            ).to_dict()

        @self.app.route('/api/solve', methods=['POST'])
        def solve_problem():
            """OCR识别API端点"""
            return self._handle_ocr_request()

        @self.app.route('/api/history', methods=['GET'])
        def get_history():
            """获取OCR识别历史记录"""
            return self._handle_history_request()

        @self.app.route('/api/record/<int:record_id>', methods=['GET'])
        def get_record(record_id):
            """获取特定OCR记录"""
            return self._handle_get_record_request(record_id)

        @self.app.route('/api/record/<int:record_id>', methods=['DELETE'])
        def delete_record(record_id):
            """删除OCR记录"""
            return self._handle_delete_record_request(record_id)

        
    def _handle_ocr_request(self):
        """处理OCR识别请求"""
        print("🔍 [DEBUG] /api/solve 被调用")

        try:
            # 检查是否有文件上传
            if 'image' not in request.files:
                return ApiResponse.error_response(
                    "没有上传图片",
                    "请选择一张包含文字的图片"
                ).to_dict(), 400

            file = request.files['image']
            if file.filename == '':
                return ApiResponse.error_response(
                    "没有选择文件",
                    "请选择一张图片"
                ).to_dict(), 400

            # 验证文件类型
            if not self._allowed_file(file.filename):
                return ApiResponse.error_response(
                    "不支持的文件格式",
                    "请上传 JPG, PNG, GIF 或 BMP 格式的图片"
                ).to_dict(), 400

            # 验证文件大小
            if not self._validate_file_size(file):
                return ApiResponse.error_response(
                    "文件过大",
                    f"文件大小不能超过 {self.config.MAX_CONTENT_LENGTH // (1024*1024)}MB"
                ).to_dict(), 400

            # 处理OCR识别
            filename = secure_filename(file.filename)
            ocr_result = self.ocr_service.process_image(file, filename)

            # 保存文件到uploads目录
            saved_filepath = self._save_uploaded_file(file, filename)

            # 保存OCR结果到数据库
            record_id = self.ocr_service.save_ocr_result(filename, saved_filepath, ocr_result)

            # 构建返回结果
            result_data = {
                'ocr_info': {
                    'recognized_text': ocr_result.recognized_text,
                    'words_count': ocr_result.words_count,
                    'ocr_confidence': ocr_result.confidence_score,
                    'processing_time': ocr_result.processing_time,
                    'record_id': record_id
                }
            }

            return ApiResponse.success_response(
                "OCR识别完成",
                result_data
            ).to_dict()

        except Exception as e:
            print(f"OCR处理异常: {e}")
            return ApiResponse.error_response(
                "处理失败",
                str(e)
            ).to_dict(), 500

    def _handle_history_request(self):
        """处理历史记录请求"""
        try:
            # 获取查询参数
            limit = request.args.get('limit', 10, type=int)

            # 限制查询数量
            if limit > 100:
                limit = 100
            elif limit < 1:
                limit = 10

            # 获取历史记录
            history_records = self.ocr_service.get_ocr_history(limit)

            # 转换为字典格式
            history_data = [record.to_dict() for record in history_records]

            return ApiResponse.success_response(
                "获取历史记录成功",
                {
                    'data': history_data,
                    'total': len(history_data)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取历史记录异常: {e}")
            return ApiResponse.error_response(
                "获取历史记录失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_record_request(self, record_id):
        """处理获取单个记录请求"""
        try:
            record = self.ocr_service.get_ocr_by_id(record_id)

            if not record:
                return ApiResponse.error_response(
                    "记录不存在",
                    f"未找到ID为 {record_id} 的OCR记录"
                ).to_dict(), 404

            return ApiResponse.success_response(
                "获取记录成功",
                record.to_dict()
            ).to_dict()

        except Exception as e:
            print(f"获取OCR记录异常: {e}")
            return ApiResponse.error_response(
                "获取记录失败",
                str(e)
            ).to_dict(), 500

    def _handle_delete_record_request(self, record_id):
        """处理删除记录请求"""
        try:
            success = self.ocr_service.delete_ocr_record(record_id)

            if not success:
                return ApiResponse.error_response(
                    "删除失败",
                    f"无法删除ID为 {record_id} 的OCR记录"
                ).to_dict(), 404

            return ApiResponse.success_response(
                "删除记录成功",
                {'deleted_id': record_id}
            ).to_dict()

        except Exception as e:
            print(f"删除OCR记录异常: {e}")
            return ApiResponse.error_response(
                "删除记录失败",
                str(e)
            ).to_dict(), 500

    def _allowed_file(self, filename):
        """检查文件类型是否允许"""
        if not filename:
            return False
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions

    def _validate_file_size(self, file):
        """验证文件大小"""
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # 重置文件指针

        return file_size <= self.config.MAX_CONTENT_LENGTH

    def _save_uploaded_file(self, file, filename):
        """保存上传的文件"""
        # 生成唯一文件名
        file_extension = os.path.splitext(filename)[1]
        unique_filename = f"ocr_{uuid.uuid4().hex[:8]}{file_extension}"

        # 确保上传目录存在
        os.makedirs(self.config.UPLOAD_FOLDER, exist_ok=True)

        # 保存文件
        filepath = os.path.join(self.config.UPLOAD_FOLDER, unique_filename)
        file.save(filepath)

        # 返回相对于uploads目录的路径，用于前端访问
        return os.path.join('uploads', unique_filename).replace('\\', '/')