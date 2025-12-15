from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import mysql.connector
from mysql.connector import Error
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app_config import Config


class BaseRepository(ABC):
    """基础数据访问层抽象类"""

    def __init__(self):
        self.connection = None
        self.config = Config()

    def get_connection(self):
        """获取数据库连接"""
        try:
            if not self.connection or not self.connection.is_connected():
                self.connection = mysql.connector.connect(
                    host=self.config.DB_HOST,
                    port=self.config.DB_PORT,
                    user=self.config.DB_USER,
                    password=self.config.DB_PASSWORD,
                    database=self.config.DB_NAME,
                    charset='utf8mb4'
                )
            return self.connection
        except Error as e:
            print(f"数据库连接失败: {e}")
            raise

    def close_connection(self):
        """关闭数据库连接"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """执行查询语句"""
        connection = self.get_connection()
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Error as e:
            print(f"查询执行失败: {e}")
            raise
        finally:
            if connection.is_connected():
                connection.close()

    def execute_update(self, query: str, params: tuple = None) -> int:
        """执行更新语句（INSERT, UPDATE, DELETE）"""
        connection = self.get_connection()
        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(query, params)
            connection.commit()
            last_id = cursor.lastrowid
            print(f"🔍 [DEBUG] SQL执行完成，返回ID: {last_id}")
            return last_id
        except Error as e:
            connection.rollback()
            print(f"❌ 更新执行失败: {e}")
            print(f"🔍 [DEBUG] SQL: {query}")
            print(f"🔍 [DEBUG] 参数: {params}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection.is_connected():
                connection.close()

    def is_connected(self) -> bool:
        """检查数据库连接状态"""
        try:
            return self.connection and self.connection.is_connected()
        except:
            return False