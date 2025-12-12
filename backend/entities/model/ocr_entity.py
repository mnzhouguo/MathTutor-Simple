from datetime import datetime
from typing import Optional, Dict, Any


class OcrEntity:
    """OCR数据库实体类 - 对应 ocr_results 表"""

    def __init__(
        self,
        id: Optional[int] = None,
        filename: Optional[str] = None,
        file_path: Optional[str] = None,
        recognized_text: Optional[str] = None,
        confidence_score: Optional[float] = None,
        words_count: Optional[int] = None,
        raw_json: Optional[str] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.filename = filename
        self.file_path = file_path
        self.recognized_text = recognized_text
        self.confidence_score = confidence_score
        self.words_count = words_count
        self.raw_json = raw_json
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'id': self.id,
            'filename': self.filename,
            'file_path': self.file_path,
            'recognized_text': self.recognized_text,
            'confidence_score': float(self.confidence_score) if self.confidence_score else 0,
            'words_count': self.words_count if self.words_count else 0,
            'raw_json': self.raw_json,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OcrEntity':
        """从字典创建实体"""
        return cls(
            id=data.get('id'),
            filename=data.get('filename'),
            file_path=data.get('file_path'),
            recognized_text=data.get('recognized_text'),
            confidence_score=data.get('confidence_score'),
            words_count=data.get('words_count'),
            raw_json=data.get('raw_json'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def __repr__(self) -> str:
        return (f"OcrEntity(id={self.id}, filename='{self.filename}', "
                f"words_count={self.words_count}, confidence={self.confidence_score})")