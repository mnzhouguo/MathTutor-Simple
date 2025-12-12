from typing import Dict, Any


class ApiResponse:
    """API响应实体类"""

    def __init__(self, success: bool = True, message: str = "", data: Any = None, error: str = None):
        self.success = success
        self.message = message
        self.data = data
        self.error = error

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = {
            'success': self.success,
            'message': self.message
        }

        if self.data is not None:
            result['data'] = self.data

        if self.error:
            result['error'] = self.error

        return result

    @classmethod
    def success_response(cls, message: str, data: Any = None) -> 'ApiResponse':
        """创建成功响应"""
        return cls(success=True, message=message, data=data)

    @classmethod
    def error_response(cls, message: str, error: str = None) -> 'ApiResponse':
        """创建错误响应"""
        return cls(success=False, message=message, error=error)


# 添加注释  
class OcrProcessResult:
    """OCR处理结果实体类。

    Attributes:
        recognized_text (str): 识别出的文本内容（已拼接为单一字符串）。
        words_count (int): 识别出的词或字符数量（视实现而定，通常为词数）。
        confidence_score (float): 置信度评分，通常在 0.0 到 1.0 之间，表示识别结果的可信程度。
        processing_time (float): OCR 处理耗时，单位为秒。
        raw_ocr_data (Dict[str, Any]): 原始 OCR 返回的详细数据（如每个单词的位置、逐词置信度、布局信息等），用于调试或进一步处理。

    用法示例:
        >>> result = OcrProcessResult(
        ...     recognized_text="示例文本",
        ...     words_count=2,
        ...     confidence_score=0.95,
        ...     processing_time=0.12,
        ...     raw_ocr_data={"blocks": [...]}
        ... )
    """
    """OCR处理结果实体类"""

    def __init__(
        self,
        recognized_text: str,
        words_count: int,
        confidence_score: float,
        processing_time: float,
        raw_ocr_data: Dict[str, Any]
    ):
        self.recognized_text = recognized_text
        self.words_count = words_count
        self.confidence_score = confidence_score
        self.processing_time = processing_time
        self.raw_ocr_data = raw_ocr_data

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'recognized_text': self.recognized_text,
            'words_count': self.words_count,
            'confidence_score': self.confidence_score,
            'processing_time': self.processing_time,
            'raw_data': self.raw_ocr_data
        }