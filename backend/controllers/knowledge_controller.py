import sys
import os
from flask import request, jsonify
from repositories.knowledge_repository import KnowledgeRepository
from entities.knowledge_entity import KnowledgePoint
from entities.models import ApiResponse

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app_config import Config


class KnowledgeController:
    """知识点控制器层"""

    def __init__(self, app):
        self.app = app
        self.knowledge_repo = KnowledgeRepository()
        self.config = Config()
        self._register_routes()

    def _register_routes(self):
        """注册API路由"""

        @self.app.route('/api/knowledge', methods=['GET'])
        def get_knowledge_points():
            """获取所有知识点"""
            return self._handle_get_knowledge_points()

        @self.app.route('/api/knowledge/modules', methods=['GET'])
        def get_knowledge_modules():
            """获取所有知识模块"""
            return self._handle_get_knowledge_modules()

        @self.app.route('/api/knowledge/grades', methods=['GET'])
        def get_knowledge_grades():
            """获取所有年级"""
            return self._handle_get_knowledge_grades()

        @self.app.route('/api/knowledge/grade/<int:grade>/semester/<string:semester>', methods=['GET'])
        def get_knowledge_points_by_grade_semester(grade, semester):
            """根据年级和学期获取知识点"""
            return self._handle_get_knowledge_points_by_grade_semester(grade, semester)

        @self.app.route('/api/knowledge/modules/grade/<int:grade>/semester/<string:semester>', methods=['GET'])
        def get_modules_by_grade_semester(grade, semester):
            """根据年级和学期获取知识模块"""
            return self._handle_get_modules_by_grade_semester(grade, semester)

        @self.app.route('/api/knowledge/module/<string:module>', methods=['GET'])
        def get_knowledge_points_by_module(module):
            """根据模块获取知识点"""
            return self._handle_get_knowledge_points_by_module(module)

        @self.app.route('/api/knowledge/<int:knowledge_id>', methods=['GET'])
        def get_knowledge_point(knowledge_id):
            """获取单个知识点"""
            return self._handle_get_knowledge_point(knowledge_id)

        @self.app.route('/api/knowledge', methods=['POST'])
        def add_knowledge_point():
            """添加知识点"""
            return self._handle_add_knowledge_point()

        @self.app.route('/api/knowledge/<int:knowledge_id>', methods=['PUT'])
        def update_knowledge_point(knowledge_id):
            """更新知识点"""
            return self._handle_update_knowledge_point(knowledge_id)

        @self.app.route('/api/knowledge/<int:knowledge_id>', methods=['DELETE'])
        def delete_knowledge_point(knowledge_id):
            """删除知识点"""
            return self._handle_delete_knowledge_point(knowledge_id)

        @self.app.route('/api/knowledge/clear-and-import', methods=['POST'])
        def clear_and_import_knowledge():
            """清空并导入新数据"""
            return self._handle_clear_and_import_knowledge()

    def _handle_get_knowledge_points(self):
        """处理获取所有知识点的请求"""
        try:
            knowledge_points = self.knowledge_repo.get_all_knowledge_points()
            knowledge_data = [kp.to_dict() for kp in knowledge_points]

            return ApiResponse.success_response(
                "获取知识点成功",
                {
                    'data': knowledge_data,
                    'total': len(knowledge_data)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取知识点异常: {e}")
            return ApiResponse.error_response(
                "获取知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_knowledge_modules(self):
        """处理获取知识模块的请求"""
        try:
            modules = self.knowledge_repo.get_all_modules()

            return ApiResponse.success_response(
                "获取知识模块成功",
                {
                    'data': modules,
                    'total': len(modules)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取知识模块异常: {e}")
            return ApiResponse.error_response(
                "获取知识模块失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_knowledge_grades(self):
        """处理获取年级的请求"""
        try:
            grades = self.knowledge_repo.get_all_grades()

            return ApiResponse.success_response(
                "获取年级成功",
                {
                    'data': grades,
                    'total': len(grades)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取年级异常: {e}")
            return ApiResponse.error_response(
                "获取年级失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_knowledge_points_by_grade_semester(self, grade, semester):
        """处理根据年级和学期获取知识点的请求"""
        try:
            knowledge_points = self.knowledge_repo.get_knowledge_points_by_grade_semester(grade, semester)
            knowledge_data = [kp.to_dict() for kp in knowledge_points]

            return ApiResponse.success_response(
                f"获取{grade}年级{semester}知识点成功",
                {
                    'grade': grade,
                    'semester': semester,
                    'data': knowledge_data,
                    'total': len(knowledge_data)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取年级学期知识点异常: {e}")
            return ApiResponse.error_response(
                "获取年级学期知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_modules_by_grade_semester(self, grade, semester):
        """处理根据年级和学期获取知识模块的请求"""
        try:
            modules = self.knowledge_repo.get_modules_by_grade_semester(grade, semester)

            return ApiResponse.success_response(
                f"获取{grade}年级{semester}知识模块成功",
                {
                    'grade': grade,
                    'semester': semester,
                    'data': modules,
                    'total': len(modules)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取年级学期知识模块异常: {e}")
            return ApiResponse.error_response(
                "获取年级学期知识模块失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_knowledge_points_by_module(self, module):
        """处理根据模块获取知识点的请求"""
        try:
            knowledge_points = self.knowledge_repo.get_knowledge_points_by_module(module)
            knowledge_data = [kp.to_dict() for kp in knowledge_points]

            return ApiResponse.success_response(
                f"获取模块'{module}'的知识点成功",
                {
                    'module': module,
                    'data': knowledge_data,
                    'total': len(knowledge_data)
                }
            ).to_dict()

        except Exception as e:
            print(f"获取模块知识点异常: {e}")
            return ApiResponse.error_response(
                "获取模块知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_get_knowledge_point(self, knowledge_id):
        """处理获取单个知识点的请求"""
        try:
            knowledge_point = self.knowledge_repo.get_knowledge_point_by_id(knowledge_id)

            if not knowledge_point:
                return ApiResponse.error_response(
                    "知识点不存在",
                    f"未找到ID为 {knowledge_id} 的知识点"
                ).to_dict(), 404

            return ApiResponse.success_response(
                "获取知识点成功",
                knowledge_point.to_dict()
            ).to_dict()

        except Exception as e:
            print(f"获取知识点异常: {e}")
            return ApiResponse.error_response(
                "获取知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_add_knowledge_point(self):
        """处理添加知识点的请求"""
        try:
            data = request.get_json()
            if not data:
                return ApiResponse.error_response(
                    "请求数据为空",
                    "请提供知识点数据"
                ).to_dict(), 400

            # 验证必填字段
            required_fields = ['grade', 'semester', 'module', 'core_point', 'specific_points', 'key_methods', 'frequency']
            for field in required_fields:
                if field not in data or not data[field]:
                    return ApiResponse.error_response(
                        f"缺少必填字段: {field}",
                        f"字段 '{field}' 不能为空"
                    ).to_dict(), 400

            # 验证年级范围
            if not isinstance(data['grade'], int) or data['grade'] < 1 or data['grade'] > 9:
                return ApiResponse.error_response(
                    "年级范围错误",
                    "年级必须在1-9之间"
                ).to_dict(), 400

            # 验证学期
            if data['semester'] not in ['上册', '下册']:
                return ApiResponse.error_response(
                    "学期错误",
                    "学期必须是'上册'或'下册'"
                ).to_dict(), 400

            # 创建知识点对象
            knowledge_point = KnowledgePoint(
                grade=data['grade'],
                semester=data['semester'],
                module=data['module'],
                core_point=data['core_point'],
                specific_points=data['specific_points'],
                key_methods=data['key_methods'],
                frequency=data['frequency']
            )

            # 添加到数据库
            knowledge_id = self.knowledge_repo.add_knowledge_point(knowledge_point)

            return ApiResponse.success_response(
                "添加知识点成功",
                {
                    'id': knowledge_id,
                    'message': '知识点已成功添加'
                }
            ).to_dict(), 201

        except Exception as e:
            print(f"添加知识点异常: {e}")
            return ApiResponse.error_response(
                "添加知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_update_knowledge_point(self, knowledge_id):
        """处理更新知识点的请求"""
        try:
            data = request.get_json()
            if not data:
                return ApiResponse.error_response(
                    "请求数据为空",
                    "请提供知识点数据"
                ).to_dict(), 400

            # 先检查知识点是否存在
            existing_kp = self.knowledge_repo.get_knowledge_point_by_id(knowledge_id)
            if not existing_kp:
                return ApiResponse.error_response(
                    "知识点不存在",
                    f"未找到ID为 {knowledge_id} 的知识点"
                ).to_dict(), 404

            # 验证必填字段
            required_fields = ['grade', 'semester', 'module', 'core_point', 'specific_points', 'key_methods', 'frequency']
            for field in required_fields:
                if field not in data or not data[field]:
                    return ApiResponse.error_response(
                        f"缺少必填字段: {field}",
                        f"字段 '{field}' 不能为空"
                    ).to_dict(), 400

            # 验证年级范围
            if not isinstance(data['grade'], int) or data['grade'] < 1 or data['grade'] > 9:
                return ApiResponse.error_response(
                    "年级范围错误",
                    "年级必须在1-9之间"
                ).to_dict(), 400

            # 验证学期
            if data['semester'] not in ['上册', '下册']:
                return ApiResponse.error_response(
                    "学期错误",
                    "学期必须是'上册'或'下册'"
                ).to_dict(), 400

            # 创建更新后的知识点对象
            knowledge_point = KnowledgePoint(
                id=knowledge_id,
                grade=data['grade'],
                semester=data['semester'],
                module=data['module'],
                core_point=data['core_point'],
                specific_points=data['specific_points'],
                key_methods=data['key_methods'],
                frequency=data['frequency']
            )

            # 更新数据库
            success = self.knowledge_repo.update_knowledge_point(knowledge_point)

            if success:
                return ApiResponse.success_response(
                    "更新知识点成功",
                    {
                        'id': knowledge_id,
                        'message': '知识点已成功更新'
                    }
                ).to_dict()
            else:
                return ApiResponse.error_response(
                    "更新失败",
                    "知识点更新失败"
                ).to_dict(), 500

        except Exception as e:
            print(f"更新知识点异常: {e}")
            return ApiResponse.error_response(
                "更新知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_delete_knowledge_point(self, knowledge_id):
        """处理删除知识点的请求"""
        try:
            # 先检查知识点是否存在
            existing_kp = self.knowledge_repo.get_knowledge_point_by_id(knowledge_id)
            if not existing_kp:
                return ApiResponse.error_response(
                    "知识点不存在",
                    f"未找到ID为 {knowledge_id} 的知识点"
                ).to_dict(), 404

            # 从数据库删除
            success = self.knowledge_repo.delete_knowledge_point(knowledge_id)

            if success:
                return ApiResponse.success_response(
                    "删除知识点成功",
                    {
                        'id': knowledge_id,
                        'message': '知识点已成功删除'
                    }
                ).to_dict()
            else:
                return ApiResponse.error_response(
                    "删除失败",
                    "知识点删除失败"
                ).to_dict(), 500

        except Exception as e:
            print(f"删除知识点异常: {e}")
            return ApiResponse.error_response(
                "删除知识点失败",
                str(e)
            ).to_dict(), 500

    def _handle_clear_and_import_knowledge(self):
        """处理清空并导入新数据的请求"""
        try:
            # 清空现有数据
            if not self.knowledge_repo.clear_all_data():
                return ApiResponse.error_response(
                    "数据清理失败",
                    "清空现有数据时发生错误"
                ).to_dict(), 500

            # 导入新数据
            if not self.knowledge_repo.import_new_table_data():
                return ApiResponse.error_response(
                    "数据导入失败",
                    "导入新数据时发生错误"
                ).to_dict(), 500

            return ApiResponse.success_response(
                "数据更新成功",
                {
                    'message': '已成功清空旧数据并导入新的知识点数据',
                    'modules': ['数与式的深度运算', '方程与应用', '数轴与动态几何'],
                    'total_count': 9
                }
            ).to_dict()

        except Exception as e:
            print(f"清空导入数据异常: {e}")
            return ApiResponse.error_response(
                "数据更新失败",
                str(e)
            ).to_dict(), 500