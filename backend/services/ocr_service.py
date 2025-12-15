import os
import time
import json
import tempfile
from typing import Optional, List
from datetime import datetime

from utils.baidu_ocr import BaiduOCRClient
from repositories.ocr_repository import OcrRepository
from entities.models import OcrProcessResult, ApiResponse
from entities.model.ocr_entity import OcrEntity as OcrRecord
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app_config import Config


class OcrService:
    """OCR处理服务层"""

    def __init__(self):
        self.ocr_client = BaiduOCRClient()
        self.ocr_repository = OcrRepository()
        self.config = Config()

    def initialize(self) -> bool:
        """初始化服务"""
        try:
            # 创建数据库表
            self.ocr_repository.create_table()
            return True
        except Exception as e:
            print(f"OCR服务初始化失败: {e}")
            return False

    def process_image(self, image_file, filename: str) -> OcrProcessResult:
        """处理图片OCR识别"""
        start_time = time.time()

        try:
            # 保存临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
                image_file.save(temp_file.name)
                temp_path = temp_file.name

            try:
                # 调用OCR识别
                print("正在调用百度OCR识别图片...")
                raw_ocr_result = self.ocr_client.recognize_image(temp_path)

                if 'error' in raw_ocr_result:
                    raise Exception(f"OCR识别失败: {raw_ocr_result['error']}")

                # 解析OCR结果
                processed_result = self._parse_ocr_result(raw_ocr_result)

                processing_time = round(time.time() - start_time, 2)

                return OcrProcessResult(
                    recognized_text=processed_result['text'],
                    words_count=processed_result['word_count'],
                    confidence_score=processed_result['confidence'],
                    processing_time=processing_time,
                    raw_ocr_data=raw_ocr_result
                )

            finally:
                # 清理临时文件
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        except Exception as e:
            print(f"OCR处理失败: {e}")
            raise

    def save_ocr_result(
        self,
        filename: str,
        file_path: str,
        ocr_result: OcrProcessResult
    ) -> Optional[int]:
        """保存OCR识别结果到数据库"""
        try:
            # 创建OCR记录实体
            ocr_record = OcrRecord(
                filename=filename,
                file_path=file_path,
                recognized_text=ocr_result.recognized_text,
                confidence_score=ocr_result.confidence_score,
                words_count=ocr_result.words_count,
                raw_json=json.dumps(ocr_result.raw_ocr_data, ensure_ascii=False, indent=2)
            )

            # 保存到数据库
            record_id = self.ocr_repository.save(ocr_record)

            if record_id:
                print(f"OCR结果已保存到数据库，记录ID: {record_id}")
            else:
                print("警告: OCR结果保存到数据库失败")

            return record_id

        except Exception as e:
            print(f"保存OCR结果失败: {e}")
            return None

    def get_ocr_history(self, limit: int = 10) -> List[OcrRecord]:
        """获取OCR识别历史记录"""
        try:
            # 限制查询数量
            if limit > 100:
                limit = 100
            elif limit < 1:
                limit = 10

            return self.ocr_repository.find_all(limit=limit)
        except Exception as e:
            print(f"获取OCR历史记录失败: {e}")
            return []

    def get_ocr_by_id(self, record_id: int) -> Optional[OcrRecord]:
        """根据ID获取OCR记录"""
        try:
            return self.ocr_repository.find_by_id(record_id)
        except Exception as e:
            print(f"获取OCR记录失败: {e}")
            return None

    def delete_ocr_record(self, record_id: int) -> bool:
        """删除OCR记录"""
        try:
            # 先获取记录信息，删除相关文件
            record = self.ocr_repository.find_by_id(record_id)
            if record and record.file_path and os.path.exists(record.file_path):
                os.remove(record.file_path)

            # 删除数据库记录
            return self.ocr_repository.delete_by_id(record_id)
        except Exception as e:
            print(f"删除OCR记录失败: {e}")
            return False

    def get_statistics(self) -> dict:
        """获取OCR识别统计信息"""
        try:
            total_count = self.ocr_repository.count_all()
            return {
                'total_records': total_count,
                'service_status': 'running',
                'last_updated': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"获取统计信息失败: {e}")
            return {
                'total_records': 0,
                'service_status': 'error',
                'error': str(e)
            }

    def _parse_ocr_result(self, ocr_result: dict) -> dict:
        """解析OCR识别结果"""
        recognized_text = ""
        words_count = 0
        confidence = 0.0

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
            confidence = total_confidence / confidence_count if confidence_count > 0 else 0

        # 处理标准百度OCR API返回格式（备用）
        elif 'words_result' in ocr_result:
            words_list = []
            total_confidence = 0
            confidence_count = 0

            for item in ocr_result.get('words_result', []):
                word_text = item.get('words', '').strip()
                if word_text:
                    words_list.append(word_text)
                    confidence_val = item.get('probability', 0)
                    if confidence_val > 0:
                        total_confidence += confidence_val
                        confidence_count += 1

            recognized_text = '\n'.join(words_list) if words_list else ''
            words_count = len(words_list)
            confidence = total_confidence / confidence_count if confidence_count > 0 else 0

        return {
            'text': recognized_text,
            'word_count': words_count,
            'confidence': confidence
        }