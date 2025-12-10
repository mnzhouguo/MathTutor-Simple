"""
智谱AI客户端模块
使用OpenAI兼容格式调用智谱AI API
"""

import base64
import json
import time
from openai import OpenAI
from config import Config


class ZhipuClient:
    """智谱AI客户端类"""

    def __init__(self, api_key=None, base_url=None):
        """
        初始化智谱AI客户端

        Args:
            api_key (str, optional): 智谱AI API密钥，如果不提供则使用配置文件中的值
            base_url (str, optional): API基础URL，如果不提供则使用配置文件中的值
        """
        self.api_key = api_key or Config.ZHIPU_API_KEY
        self.base_url = base_url or Config.ZHIPU_BASE_URL
        self.model = Config.AI_MODEL
        self.temperature = Config.AI_TEMPERATURE
        self.max_tokens = Config.AI_MAX_TOKENS
        self.system_prompt = Config.SYSTEM_PROMPT

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=30.0,  # 30秒超时
            max_retries=3,  # 最大重试次数
            http_client=None  # 使用默认HTTP客户端
        )

    def encode_image_to_base64(self, image_path):
        """
        将图片转换为base64编码

        Args:
            image_path (str): 图片文件路径

        Returns:
            str: base64编码的图片字符串
        """
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def solve_math_problem(self, image_base64=None, problem_text=None,
                          model=None, temperature=None, max_tokens=None):
        """
        使用智谱AI解答数学题目

        Args:
            image_base64 (str, optional): base64编码的图片
            problem_text (str, optional): 题目文字描述
            model (str, optional): 使用的模型名称，如果不提供则使用配置文件中的值
            temperature (float, optional): 温度参数，如果不提供则使用配置文件中的值
            max_tokens (int, optional): 最大生成token数，如果不提供则使用配置文件中的值

        Returns:
            dict: 解题结果，包含题目理解、解题步骤、答案等信息
        """
        # 使用配置文件中的参数，如果方法参数中有提供则覆盖
        model = model or self.model
        temperature = temperature if temperature is not None else self.temperature
        max_tokens = max_tokens or self.max_tokens
        system_prompt = self.system_prompt

        # 构建消息列表
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        # 构建用户消息内容
        content = []
        if image_base64:
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{image_base64}"
                }
            })

        if problem_text:
            content.append({
                "type": "text",
                "text": f"题目文字：{problem_text}\n请解答这道数学题。"
            })
        else:
            content.append({
                "type": "text",
                "text": "请解答图片中的数学题。"
            })

        messages.append({
            "role": "user",
            "content": content
        })

        try:
            # 使用OpenAI客户端调用API
            print(f"正在调用智谱AI API，模型: {model}")

            # 添加重试机制
            max_retries = 3
            response = None
            for attempt in range(max_retries):
                try:
                    response = self.client.chat.completions.create(
                        model=model,
                        messages=messages,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                    break  # 成功则跳出重试循环
                except Exception as e:
                    if attempt == max_retries - 1:  # 最后一次重试
                        raise e
                    print(f"连接失败，正在重试 ({attempt + 1}/{max_retries}): {str(e)}")
                    time.sleep(2 ** attempt)  # 指数退避

            # 获取响应内容
            content = response.choices[0].message.content
            print(f"API响应内容: {content[:200]}...")  # 只打印前200个字符

            # 尝试解析JSON
            try:
                parsed_result = json.loads(content)
                print(f"JSON解析成功，包含字段: {list(parsed_result.keys()) if isinstance(parsed_result, dict) else '非字典类型'}")
                return parsed_result
            except json.JSONDecodeError as e:
                # 如果JSON解析失败，返回原始内容
                print(f"JSON解析失败: {str(e)}")
                return {
                    "understanding": "AI解析内容",
                    "steps": [{"step": 1, "description": content, "explanation": ""}],
                    "answer": "请查看详细解答",
                    "knowledge_points": [],
                    "tips": ""
                }

        except Exception as e:
            print(f"API调用异常: {str(e)}")
            return {
                "error": f"请求失败: {str(e)}",
                "message": "请稍后重试"
            }

    def solve_math_problem_stream(self, image_base64=None, problem_text=None,
                                model=None, temperature=None, max_tokens=None):
        """
        使用智谱AI流式解答数学题目

        Args:
            image_base64 (str, optional): base64编码的图片
            problem_text (str, optional): 题目文字描述
            model (str, optional): 使用的模型名称，如果不提供则使用配置文件中的值
            temperature (float, optional): 温度参数，如果不提供则使用配置文件中的值
            max_tokens (int, optional): 最大生成token数，如果不提供则使用配置文件中的值

        Yields:
            dict: 流式响应的片段
        """
        # 使用配置文件中的参数，如果方法参数中有提供则覆盖
        model = model or self.model
        temperature = temperature if temperature is not None else self.temperature
        max_tokens = max_tokens or self.max_tokens
        system_prompt = self.system_prompt

        # 构建消息列表
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        # 构建用户消息内容
        content = []
        if image_base64:
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{image_base64}"
                }
            })

        if problem_text:
            content.append({
                "type": "text",
                "text": f"题目文字：{problem_text}\n请解答这道数学题。"
            })
        else:
            content.append({
                "type": "text",
                "text": "请解答图片中的数学题。"
            })

        messages.append({
            "role": "user",
            "content": content
        })

        try:
            # 发送思考开始信号
            yield {
                "type": "thinking",
                "message": "正在分析题目..."
            }

            # 使用OpenAI客户端流式调用API
            print(f"正在调用智谱AI API（流式），模型: {model}")

            # 添加重试机制
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    stream = self.client.chat.completions.create(
                        model=model,
                        messages=messages,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        stream=True
                    )
                    break  # 成功则跳出重试循环
                except Exception as e:
                    if attempt == max_retries - 1:  # 最后一次重试
                        raise e
                    print(f"连接失败，正在重试 ({attempt + 1}/{max_retries}): {str(e)}")
                    time.sleep(2 ** attempt)  # 指数退避

            full_content = ""
            current_section = None
            buffer = ""

            try:
                for chunk in stream:
                    if chunk.choices and chunk.choices[0] and chunk.choices[0].delta and chunk.choices[0].delta.content:
                        content_piece = chunk.choices[0].delta.content
                        full_content += content_piece
                        buffer += content_piece

                        # 检查是否是JSON格式
                        if buffer.strip().startswith('{') and buffer.strip().endswith('}'):
                            try:
                                # 尝试解析完整的JSON
                                parsed_data = json.loads(buffer)

                                # 发送完整的解析结果
                                yield {
                                    "type": "result",
                                    "data": parsed_data
                                }

                                # 解析完成，返回
                                return

                            except json.JSONDecodeError:
                                # JSON不完整，继续累积
                                pass
                        else:
                            # 发送实时内容片段
                            yield {
                                "type": "content",
                                "content": content_piece,
                                "full_content": full_content
                            }
            except Exception as stream_error:
                print(f"流式数据处理异常: {str(stream_error)}")
                # 如果有部分内容，尝试解析
                if full_content:
                    result = self._parse_unstructured_response(full_content)
                    yield {
                        "type": "result",
                        "data": result
                    }
                else:
                    raise stream_error

            # 如果没有解析出完整JSON，尝试构造结果
            if not buffer.strip().startswith('{'):
                # 基于内容构造结构化结果
                result = self._parse_unstructured_response(full_content)
                yield {
                    "type": "result",
                    "data": result
                }

        except Exception as e:
            print(f"流式API调用异常: {str(e)}")
            yield {
                "type": "error",
                "error": f"请求失败: {str(e)}",
                "message": "请稍后重试"
            }

    def solve_math_problem_stream_from_file(self, image_path, problem_text=None):
        """
        从图片文件流式解答数学题目

        Args:
            image_path (str): 图片文件路径
            problem_text (str, optional): 题目文字描述

        Yields:
            dict: 流式响应的片段
        """
        image_base64 = self.encode_image_to_base64(image_path)
        yield from self.solve_math_problem_stream(image_base64=image_base64, problem_text=problem_text)

    def _parse_unstructured_response(self, content):
        """
        解析非结构化的响应内容为结构化结果

        Args:
            content (str): AI响应的文本内容

        Returns:
            dict: 结构化的解题结果
        """
        # 简单的内容解析逻辑
        lines = content.split('\n')
        result = {
            "understanding": "",
            "steps": [],
            "answer": "",
            "knowledge_points": [],
            "tips": ""
        }

        current_section = None
        step_count = 0

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 识别不同的部分
            if any(keyword in line for keyword in ['题目', '理解', '分析']):
                current_section = 'understanding'
            elif any(keyword in line for keyword in ['步骤', '解']):
                current_section = 'steps'
                step_count += 1
                result["steps"].append({
                    "step": step_count,
                    "description": line,
                    "explanation": ""
                })
            elif any(keyword in line for keyword in ['答案', '结果']):
                current_section = 'answer'
            elif any(keyword in line for keyword in ['知识点', '考点']):
                current_section = 'knowledge_points'
            elif any(keyword in line for keyword in ['技巧', '方法']):
                current_section = 'tips'
            else:
                if current_section == 'understanding':
                    result["understanding"] += line + " "
                elif current_section == 'answer':
                    result["answer"] += line + " "
                elif current_section == 'tips':
                    result["tips"] += line + " "
                elif current_section == 'steps' and result["steps"]:
                    result["steps"][-1]["explanation"] += line + " "

        # 清理内容
        result["understanding"] = result["understanding"].strip() or "AI正在理解题目..."
        result["answer"] = result["answer"].strip() or "请查看详细解答"
        result["tips"] = result["tips"].strip() or "解题需要仔细分析题目条件"

        return result

    def test_connection(self):
        """
        测试与智谱AI API的连接

        Returns:
            bool: 连接是否成功
        """
        try:
            # 发送一个简单的测试请求
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "测试连接"}],
                max_tokens=10,
                temperature=0.1
            )
            print("API连接测试成功")
            return True
        except Exception as e:
            print(f"API连接测试失败: {str(e)}")
            return False

    def solve_math_problem_from_file(self, image_path, problem_text=None):
        """
        从图片文件解答数学题目

        Args:
            image_path (str): 图片文件路径
            problem_text (str, optional): 题目文字描述

        Returns:
            dict: 解题结果
        """
        image_base64 = self.encode_image_to_base64(image_path)
        return self.solve_math_problem(image_base64=image_base64, problem_text=problem_text)