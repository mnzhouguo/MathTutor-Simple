from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import json


@dataclass
class KnowledgePoint:
    """知识点实体类"""
    id: Optional[int] = None
    grade: int = 1  # 年级 (1-9)
    semester: str = "上册"  # 学期 (上册/下册)
    module: str = ""  # 知识模块
    core_point: str = ""  # 核心知识点
    specific_points: str = ""  # 具体考点与考查形式
    key_methods: str = ""  # 解题关键与方法
    frequency: str = ""  # 考查频次
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'grade': self.grade,
            'semester': self.semester,
            'module': self.module,
            'core_point': self.core_point,
            'specific_points': self.specific_points,
            'key_methods': self.key_methods,
            'frequency': self.frequency,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建实例"""
        return cls(
            id=data.get('id'),
            grade=data.get('grade', 1),
            semester=data.get('semester', '上册'),
            module=data.get('module', ''),
            core_point=data.get('core_point', ''),
            specific_points=data.get('specific_points', ''),
            key_methods=data.get('key_methods', ''),
            frequency=data.get('frequency', ''),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else None
        )


@dataclass
class ExampleQuestion:
    """例题实体类"""
    id: Optional[int] = None
    knowledge_point_id: Optional[int] = None  # 关联的知识点ID
    title: str = ""  # 题目标题
    content: str = ""  # 题目内容
    answer: str = ""  # 答案
    explanation: str = ""  # 解析
    difficulty: str = ""  # 难度：简单/中等/困难
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'knowledge_point_id': self.knowledge_point_id,
            'title': self.title,
            'content': self.content,
            'answer': self.answer,
            'explanation': self.explanation,
            'difficulty': self.difficulty,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建实例"""
        return cls(
            id=data.get('id'),
            knowledge_point_id=data.get('knowledge_point_id'),
            title=data.get('title', ''),
            content=data.get('content', ''),
            answer=data.get('answer', ''),
            explanation=data.get('explanation', ''),
            difficulty=data.get('difficulty', ''),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else None
        )