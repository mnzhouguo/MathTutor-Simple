from .models import ApiResponse, OcrProcessResult
from .model.ocr_entity import OcrEntity as OcrRecord

__all__ = ['OcrRecord', 'ApiResponse', 'OcrProcessResult']