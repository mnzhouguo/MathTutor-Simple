import requests
import base64
import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app_config import Config

class BaiduOCRClient:
    """百度OCR客户端"""

    def __init__(self):
        self.api_key = Config.BAIDU_API_KEY
        self.secret_key = Config.BAIDU_SECRET_KEY
        self.base_url = "https://aip.baidubce.com/rest/2.0/ocr/v1/paper_cut_edu"

    def get_access_token(self):
        """获取百度API访问令牌"""
        url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key
        }

        try:
            response = requests.post(url, params=params)
            response.raise_for_status()
            access_token = response.json().get("access_token")
            if not access_token:
                raise Exception("Failed to get access token")
            return access_token
        except requests.exceptions.RequestException as e:
            print(f"获取百度访问令牌失败: {e}")
            return None

    def recognize_image(self, image_path):
        """
        识别图片中的文字

        Args:
            image_path (str): 图片文件路径

        Returns:
            dict: OCR识别结果，包含错误信息时为None
        """
        try:
            # 获取访问令牌
            access_token = self.get_access_token()
            if not access_token:
                return {"error": "无法获取百度API访问令牌"}

            # 读取图片文件
            with open(image_path, 'rb') as f:
                image_data = f.read()

            # 将图片转换为base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')

            # 构建请求参数 - 使用paper_cut_edu API的正确参数
            url = f"{self.base_url}?access_token={access_token}"
            payload = {
                'image': image_base64,
                'language_type': 'CHN_ENG',
                'detect_direction': 'false',
                'words_type': 'handprint_mix',
                'splice_text': 'false',
                'enhance': 'false'
            }

            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json'
            }

            # 发送请求
            response = requests.post(url, headers=headers, data=payload)
            response.raise_for_status()
            response.encoding = "utf-8"

            result = response.json()

            # 检查是否有错误
            if 'error_code' in result:
                error_msg = result.get('error_msg', '未知错误')
                print(f"百度OCR识别失败: {error_msg}")
                return {"error": f"OCR识别失败: {error_msg}"}

            return result

        except FileNotFoundError:
            return {"error": f"图片文件不存在: {image_path}"}
        except requests.exceptions.RequestException as e:
            print(f"百度OCR请求失败: {e}")
            return {"error": f"OCR请求失败: {str(e)}"}
        except Exception as e:
            print(f"百度OCR处理异常: {e}")
            return {"error": f"OCR处理异常: {str(e)}"}

    def test_connection(self):
        """测试百度API连接"""
        access_token = self.get_access_token()
        return access_token is not None