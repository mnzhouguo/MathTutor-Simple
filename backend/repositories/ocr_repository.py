from typing import List, Optional
import json
from .base_repository import BaseRepository
from entities.model.ocr_entity import OcrEntity


class OcrRepository(BaseRepository):
    """OCR记录数据访问层"""

    def create_table(self):
        """创建OCR结果表"""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS ocr_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            filename VARCHAR(255) NOT NULL,
            file_path VARCHAR(500) NOT NULL,
            recognized_text TEXT,
            confidence_score DECIMAL(5,4),
            words_count INT,
            raw_json LONGTEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX idx_created_at (created_at),
            INDEX idx_filename (filename)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        try:
            self.execute_update(create_table_query)
            print("✅ OCR结果表创建成功")
        except Exception as e:
            print(f"❌ OCR结果表创建失败: {e}")
            raise

    def save(self, ocr_entity: OcrEntity) -> Optional[int]:
        """保存OCR记录"""
        try:
            print(f"🔍 [DEBUG] 开始保存OCR记录: {ocr_entity.filename}")

            insert_query = """
            INSERT INTO ocr_results (filename, file_path, recognized_text, confidence_score, words_count, raw_json)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            params = (
                ocr_entity.filename,
                ocr_entity.file_path,
                ocr_entity.recognized_text,
                ocr_entity.confidence_score,
                ocr_entity.words_count,
                ocr_entity.raw_json
            )

            print(f"🔍 [DEBUG] SQL参数: filename={ocr_entity.filename}, words_count={ocr_entity.words_count}")

            record_id = self.execute_update(insert_query, params)

            if record_id:
                print(f"✅ OCR记录保存成功，ID: {record_id}")
            else:
                print(f"❌ OCR记录保存失败，返回ID为None")

            return record_id
        except Exception as e:
            print(f"❌ 保存OCR记录异常: {e}")
            print(f"🔍 [DEBUG] 异常详情: {type(e).__name__}")
            return None

    def find_by_id(self, record_id: int) -> Optional[OcrEntity]:
        """根据ID查找OCR记录"""
        query = "SELECT * FROM ocr_results WHERE id = %s"
        try:
            results = self.execute_query(query, (record_id,))
            if results:
                return self._row_to_entity(results[0])
            return None
        except Exception as e:
            print(f"查找OCR记录失败: {e}")
            return None

    def find_all(self, limit: int = 10, offset: int = 0) -> List[OcrEntity]:
        """查找所有OCR记录（分页）"""
        query = """
        SELECT * FROM ocr_results
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """
        try:
            results = self.execute_query(query, (limit, offset))
            return [self._row_to_entity(row) for row in results]
        except Exception as e:
            print(f"查找OCR记录失败: {e}")
            return []

    def count_all(self) -> int:
        """统计所有OCR记录数量"""
        query = "SELECT COUNT(*) as total FROM ocr_results"
        try:
            result = self.execute_query(query)
            return result[0]['total'] if result else 0
        except Exception as e:
            print(f"统计OCR记录失败: {e}")
            return 0

    
    def delete_by_id(self, record_id: int) -> bool:
        """根据ID删除OCR记录"""
        try:
            delete_query = "DELETE FROM ocr_results WHERE id = %s"
            self.execute_update(delete_query, (record_id,))
            return True
        except Exception as e:
            print(f"删除OCR记录失败: {e}")
            return False

    def _row_to_entity(self, row: dict) -> OcrEntity:
        """将数据库行转换为实体对象"""
        return OcrEntity(
            id=row['id'],
            filename=row['filename'],
            file_path=row['file_path'],
            recognized_text=row['recognized_text'],
            confidence_score=float(row['confidence_score']) if row['confidence_score'] else None,
            words_count=row['words_count'],
            raw_json=row['raw_json'],
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )