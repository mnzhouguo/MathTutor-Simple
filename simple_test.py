"""
简化的智谱AI测试脚本
基于用户提供的代码示例
"""

def test_original_code():
    """测试用户提供的原始代码"""
    print("🧪 测试原始代码示例")
    print("-" * 30)

    try:
        from zai import ZhipuAiClient
        from config import Config

        # 使用配置文件中的API密钥
        api_key = Config.ZHIPU_API_KEY
        print(f"🔑 API Key: {api_key[:20]}...")

        client = ZhipuAiClient(api_key=api_key)
        print("✅ 客户端创建成功")

        # 修改为你提供的代码，但使用更简单的提示
        print("\n📸 开始图片分析测试...")
        response = client.chat.completions.create(
            model="glm-4.6v",  # 确保使用正确的模型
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
                            "text": "请用中文描述这张图片中的内容。"
                        }
                    ],
                    "role": "user"
                }
            ],
            thinking={
                "type": "enabled"
            },
            stream=True
        )

        print("🌊 流式响应:")
        reasoning_parts = []
        content_parts = []

        for i, chunk in enumerate(response):
            if chunk.choices and chunk.choices[0].delta:
                delta = chunk.choices[0].delta

                if hasattr(delta, 'reasoning_content') and delta.reasoning_content:
                    reasoning_parts.append(delta.reasoning_content)
                    print(f"[思考] {delta.reasoning_content}", end='', flush=True)

                if hasattr(delta, 'content') and delta.content:
                    content_parts.append(delta.content)
                    print(f"[回答] {delta.content}", end='', flush=True)

            # 限制最大块数，避免无限循环
            if i > 100:
                print("\n⚠️ 达到最大块数限制，停止接收")
                break

        reasoning_text = ''.join(reasoning_parts)
        content_text = ''.join(content_parts)

        print(f"\n\n✅ 测试完成!")
        print(f"思考内容长度: {len(reasoning_text)} 字符")
        print(f"回答内容长度: {len(content_text)} 字符")

        if content_text:
            print(f"回答预览: {content_text[:200]}...")
            return True
        else:
            print("❌ 未获取到回答内容")
            return False

    except ImportError as e:
        print(f"❌ 导入错误: {str(e)}")
        print("请确保已安装 zai 库: pip install zhipuai")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def test_simple_text():
    """测试简单的文本对话"""
    print("\n🧪 测试简单文本对话")
    print("-" * 30)

    try:
        from zai import ZhipuAiClient
        from config import Config

        client = ZhipuAiClient(api_key=Config.ZHIPU_API_KEY)

        response = client.chat.completions.create(
            model="glm-4.6v",
            messages=[
                {
                    "role": "user",
                    "content": "你好！"
                }
            ],
            stream=False
        )

        if response and response.choices:
            content = response.choices[0].message.content
            print(f"✅ 文本对话成功: {content}")
            return True
        else:
            print("❌ 无响应内容")
            return False

    except Exception as e:
        print(f"❌ 文本对话失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始简化测试")

    # 先测试简单文本
    text_success = test_simple_text()

    if text_success:
        # 再测试原始代码
        original_success = test_original_code()

        if original_success:
            print("\n🎉 所有测试通过！")
        else:
            print("\n⚠️ 文本测试通过，但图片测试失败")
    else:
        print("\n❌ 基础文本测试失败，请检查配置")