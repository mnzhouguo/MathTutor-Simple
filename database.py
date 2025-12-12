import mysql.connector
from mysql.connector import Error
from datetime import datetime
import json
from config import Config

class DatabaseManager:
    """MySQL数据库管理器"""

    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        """连接到MySQL数据库"""
        try:
            self.connection = mysql.connector.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME,
                charset='utf8mb4',
                collation='utf8mb4_unicode_ci'
            )

            if self.connection.is_connected():
                print("✅ MySQL数据库连接成功")
                self.create_tables()
                return True

        except Error as e:
            print(f"❌ MySQL数据库连接失败: {e}")
            self.connection = None
            return False

    def create_tables(self):
        """创建OCR结果表"""
        try:
            cursor = self.connection.cursor()

            # 创建OCR结果表
            create_ocr_table_query = """
            CREATE TABLE IF NOT EXISTS ocr_results (
                id INT AUTO_INCREMENT PRIMARY KEY,
                filename VARCHAR(255) NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                ocr_result JSON NOT NULL,
                recognized_text TEXT,
                confidence_score DECIMAL(5,2),
                words_count INT,
                raw_json LONGTEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """

            cursor.execute(create_ocr_table_query)
            self.connection.commit()
            print("✅ OCR数据库表创建成功")

        except Error as e:
            print(f"❌ 创建数据库表失败: {e}")
            self.connection.rollback()
        finally:
            cursor.close()

    def save_ocr_result(self, filename, file_path, ocr_result):
        """
        保存OCR识别结果到数据库

        Args:
            filename (str): 文件名
            file_path (str): 文件路径
            ocr_result (dict): OCR识别结果JSON

        Returns:
            int: 插入记录的ID，失败返回None
        """
        try:
            cursor = self.connection.cursor()

            # 提取识别文本
            recognized_text = ""
            confidence_score = 0.0
            words_count = 0

            # 处理paper_cut_edu API的返回格式
            if 'qus_result' in ocr_result:
                words_list = []
                total_confidence = 0
                confidence_count = 0

                for qus in ocr_result.get('qus_result', []):
                    # 遍历题目中的元素
                    for elem in qus.get('qus_element', []):
                        # 获取元素置信度
                        elem_prob = float(elem.get('elem_probability', 0))
                        if elem_prob > 0:
                            total_confidence += elem_prob
                            confidence_count += 1

                        # 遍历元素中的词汇
                        for word_info in elem.get('elem_word', []):
                            word_text = word_info.get('word', '').strip()
                            if word_text:
                                words_list.append(word_text)

                recognized_text = '\n'.join(words_list) if words_list else ''
                words_count = len(words_list)
                confidence_score = total_confidence / confidence_count if confidence_count > 0 else 0

            # 兼容标准OCR格式（备用）
            elif 'words_result' in ocr_result:
                words_list = []
                total_confidence = 0

                for word_info in ocr_result['words_result']:
                    words_list.append(word_info.get('words', ''))
                    confidence = float(word_info.get('probability', {}).get('average', 0))
                    total_confidence += confidence

                recognized_text = '\n'.join(words_list)
                words_count = len(words_list)
                confidence_score = total_confidence / words_count if words_count > 0 else 0

            # 插入OCR结果
            insert_query = """
            INSERT INTO ocr_results (filename, file_path, ocr_result, recognized_text, confidence_score, words_count, raw_json)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

            cursor.execute(insert_query, (
                filename,
                file_path,
                json.dumps(ocr_result, ensure_ascii=False),
                recognized_text,
                confidence_score,
                words_count,
                json.dumps(ocr_result, ensure_ascii=False, indent=2)
            ))

            self.connection.commit()
            record_id = cursor.lastrowid
            print(f"✅ OCR结果已保存，记录ID: {record_id}")

            return record_id

        except Error as e:
            print(f"❌ 保存OCR结果失败: {e}")
            self.connection.rollback()
            return None
        finally:
            cursor.close()

    def get_ocr_history(self, limit=10):
        """
        获取OCR识别历史记录

        Args:
            limit (int): 返回记录数量限制

        Returns:
            list: 历史记录列表
        """
        try:
            cursor = self.connection.cursor(dictionary=True)

            query = """
            SELECT id, filename, recognized_text, confidence_score, words_count, created_at, raw_json
            FROM ocr_results
            ORDER BY created_at DESC
            LIMIT %s
            """

            cursor.execute(query, (limit,))
            records = cursor.fetchall()

            # 转换日期时间格式
            for record in records:
                if record['created_at']:
                    record['created_at'] = record['created_at'].strftime('%Y-%m-%d %H:%M:%S')

            return records

        except Error as e:
            print(f"❌ 获取OCR历史失败: {e}")
            return []
        finally:
            cursor.close()

    def close(self):
        """关闭数据库连接"""
        try:
            if self.connection and self.connection.is_connected():
                self.connection.close()
                print("MySQL数据库连接已关闭")
        except:
            pass

    def is_connected(self):
        """检查数据库是否连接"""
        try:
            return self.connection and self.connection.is_connected()
        except:
            return False