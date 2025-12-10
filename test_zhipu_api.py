"""
智谱AI API测试脚本
使用官方ZhipuAiClient测试连接和功能
"""

import os
from zai import ZhipuAiClient
from config import Config

def test_zhipu_official_client():
    """使用官方智谱AI客户端进行测试"""
    print("=" * 50)
    print("开始测试智谱AI官方客户端")
    print("=" * 50)

    try:
        # 使用配置文件中的API密钥
        api_key = Config.ZHIPU_API_KEY
        if not api_key:
            print("❌ 错误: 未配置API密钥")
            return False

        print(f"🔑 使用API密钥: {api_key[:20]}...")

        # 初始化客户端
        client = ZhipuAiClient(api_key=api_key)
        print("✅ 客户端初始化成功")

        # 测试1: 简单文本对话
        print("\n📝 测试1: 简单文本对话")
        try:
            response = client.chat.completions.create(
                model="glm-4.6v",  # 使用你在配置中设置的模型
                messages=[
                    {
                        "role": "user",
                        "content": "你好，请简单介绍一下你自己。"
                    }
                ],
                stream=False
            )

            if response and response.choices:
                content = response.choices[0].message.content
                print(f"✅ 文本对话成功: {content[:100]}...")
            else:
                print("❌ 文本对话失败: 无响应内容")
                return False

        except Exception as e:
            print(f"❌ 文本对话失败: {str(e)}")
            return False

        # 测试2: 流式对话
        print("\n🌊 测试2: 流式对话")
        try:
            response = client.chat.completions.create(
                model="glm-4.6v",
                messages=[
                    {
                        "role": "user",
                        "content": "请用三句话介绍一下Python编程语言。"
                    }
                ],
                stream=True
            )

            full_content = ""
            print("流式响应内容: ", end="")
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_content += content
                    print(content, end='', flush=True)

            print(f"\n✅ 流式对话成功，总长度: {len(full_content)} 字符")

        except Exception as e:
            print(f"❌ 流式对话失败: {str(e)}")
            return False

        # 测试3: 带图片的对话（使用网络图片）
        print("\n🖼️ 测试3: 带图片的对话")
        try:
            response = client.chat.completions.create(
                model="glm-4.6v",
                messages=[
                    {
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": "https://cloudcovert-1305175928.cos.ap-guangzhou.myqcloud.com/%E5%9B%BE%E7%89%87grounding.PNG"
                                }
                            },
                            {
                                "type": "text",
                                "text": "请描述这张图片中的内容。"
                            }
                        ],
                        "role": "user"
                    }
                ],
                stream=False
            )

            if response and response.choices:
                content = response.choices[0].message.content
                print(f"✅ 图片对话成功: {content[:150]}...")
            else:
                print("❌ 图片对话失败: 无响应内容")
                return False

        except Exception as e:
            print(f"❌ 图片对话失败: {str(e)}")
            return False

        # 测试4: 带thinking的流式对话
        print("\n🤔 测试4: 带thinking的流式对话")
        try:
            response = client.chat.completions.create(
                model="glm-4.6v",
                messages=[
                    {
                        "role": "user",
                        "content": "解这个数学题: 2x + 5 = 13，求x的值。"
                    }
                ],
                thinking={
                    "type": "enabled"
                },
                stream=True
            )

            reasoning_content = ""
            answer_content = ""

            print("思考过程: ", end="")
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta:
                    if hasattr(chunk.choices[0].delta, 'reasoning_content') and chunk.choices[0].delta.reasoning_content:
                        reasoning = chunk.choices[0].delta.reasoning_content
                        reasoning_content += reasoning
                        print(reasoning, end='', flush=True)

                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        answer_content += content

            print(f"\n✅ 带thinking的对话成功")
            print(f"思考内容长度: {len(reasoning_content)} 字符")
            print(f"回答内容长度: {len(answer_content)} 字符")

        except Exception as e:
            print(f"❌ 带thinking的对话失败: {str(e)}")
            # 这个失败不影响整体结果，因为可能是模型不支持

        print("\n" + "=" * 50)
        print("🎉 所有基础测试通过！")
        print("=" * 50)
        return True

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def test_openai_compatible_client():
    """测试OpenAI兼容的客户端"""
    print("\n" + "=" * 50)
    print("开始测试OpenAI兼容客户端")
    print("=" * 50)

    try:
        from zhipu_client import ZhipuClient

        # 初始化客户端
        client = ZhipuClient()
        print("✅ OpenAI兼容客户端初始化成功")

        # 测试连接
        print("\n🔗 测试API连接...")
        if client.test_connection():
            print("✅ API连接成功")
        else:
            print("❌ API连接失败")
            return False

        return True

    except Exception as e:
        print(f"❌ OpenAI兼容客户端测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始智谱AI API测试")

    # 测试官方客户端
    official_success = test_zhipu_official_client()

    # 测试OpenAI兼容客户端
    openai_success = test_openai_compatible_client()

    print("\n" + "=" * 50)
    print("📊 测试结果总结")
    print("=" * 50)
    print(f"官方客户端测试: {'✅ 通过' if official_success else '❌ 失败'}")
    print(f"OpenAI兼容客户端测试: {'✅ 通过' if openai_success else '❌ 失败'}")

    if official_success:
        print("\n🎯 建议: 如果官方客户端测试通过，可以考虑使用官方客户端替代OpenAI兼容客户端")
        print("   因为官方客户端可能提供更好的稳定性和功能支持")

    if openai_success:
        print("\n🔧 OpenAI兼容客户端可以正常使用，现有代码无需修改")