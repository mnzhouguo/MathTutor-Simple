"""
快速测试脚本 - 可直接在Python环境中运行
基于用户提供的官方智谱AI客户端代码
"""

# 将以下代码复制到Python解释器中运行:

def run_test():
    # 1. 首先导入必要模块
    try:
        from zai import ZhipuAiClient
        from config import Config
        import os
        import base64
        print("✅ 导入成功")
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        print("请运行: pip install zhipuai")
        return False

    # 2. 获取API密钥
    api_key = Config.ZHIPU_API_KEY
    if not api_key:
        print("❌ 未找到API密钥")
        return False

    print(f"🔑 API密钥: {api_key[:20]}...")

    # 3. 创建客户端
    try:
        client = ZhipuAiClient(api_key=api_key)
        print("✅ 客户端创建成功")
    except Exception as e:
        print(f"❌ 客户端创建失败: {e}")
        return False

    # 4. 准备图片（优先使用本地）
    print("\n📸 准备图片...")
    image_url = None

    # 尝试使用本地图片
    uploads_dir = "uploads"
    if os.path.exists(uploads_dir):
        image_files = [f for f in os.listdir(uploads_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if image_files:
            # 使用第一张图片
            image_path = os.path.join(uploads_dir, image_files[0])
            try:
                with open(image_path, "rb") as img_file:
                    image_base64 = base64.b64encode(img_file.read()).decode('utf-8')

                # 确定MIME类型
                ext = os.path.splitext(image_files[0])[1].lower()
                mime_type = "image/jpeg" if ext in ['.jpg', '.jpeg'] else "image/png"

                image_url = f"data:{mime_type};base64,{image_base64}"
                print(f"📁 使用本地图片: {image_files[0]}")
            except Exception as e:
                print(f"❌ 本地图片处理失败: {e}")

    # 如果本地图片失败，使用网络图片
    if not image_url:
        image_url = "https://cloudcovert-1305175928.cos.ap-guangzhou.myqcloud.com/%E5%9B%BE%E7%89%87grounding.PNG"
        print("🌐 使用网络图片作为备选")

    # 5. 运行你的原始代码（简化版）
    print("\n🌊 开始流式测试...")
    try:
        response = client.chat.completions.create(
            model="glm-4.6v",
            messages=[
                {
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            }
                        },
                        {
                            "type": "text",
                            "text": "请用中文描述这张图片中有什么？"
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

        print("📝 接收响应中...")
        reasoning_text = ""
        answer_text = ""
        chunk_count = 0

        for chunk in response:
            chunk_count += 1

            # 安全检查
            if not chunk.choices or not chunk.choices[0]:
                continue

            delta = chunk.choices[0].delta

            # 处理思考内容
            if hasattr(delta, 'reasoning_content') and delta.reasoning_content:
                reasoning_text += delta.reasoning_content
                print(f"[思考] {delta.reasoning_content}", end='', flush=True)

            # 处理回答内容
            if hasattr(delta, 'content') and delta.content:
                answer_text += delta.content
                print(f"[回答] {delta.content}", end='', flush=True)

            # 限制最大块数，防止无限循环
            if chunk_count > 50:
                print("\n⚠️ 达到最大块数限制")
                break

        print(f"\n\n✅ 测试完成!")
        print(f"总共处理了 {chunk_count} 个数据块")
        print(f"思考内容长度: {len(reasoning_text)} 字符")
        print(f"回答内容长度: {len(answer_text)} 字符")

        if answer_text:
            print(f"\n📄 完整回答:")
            print(answer_text)
            return True
        else:
            print("❌ 未获取到回答内容")
            return False

    except Exception as e:
        print(f"❌ 流式测试失败: {e}")
        return False

# 快速文本测试
def test_simple_chat():
    """测试简单文本对话"""
    try:
        from zai import ZhipuAiClient
        from config import Config

        client = ZhipuAiClient(api_key=Config.ZHIPU_API_KEY)

        response = client.chat.completions.create(
            model="glm-4.6v",
            messages=[{"role": "user", "content": "你好，请介绍一下你自己"}],
            stream=False
        )

        if response and response.choices:
            content = response.choices[0].message.content
            print(f"✅ 文本测试成功: {content[:100]}...")
            return True
        else:
            print("❌ 文本测试失败: 无响应")
            return False

    except Exception as e:
        print(f"❌ 文本测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 开始快速测试")
    print("第一步: 测试简单对话")

    if test_simple_chat():
        print("\n第二步: 测试原始代码")
        run_test()
    else:
        print("❌ 基础测试失败，请检查配置")

# 使用说明:
# 1. 将此文件保存为 quick_test.py
# 2. 运行: python quick_test.py
# 3. 或直接复制函数到Python解释器中执行

# 也可以直接在Python解释器中运行以下代码:
"""
# 直接在Python解释器中运行的代码:

from zai import ZhipuAiClient
from config import Config
import os
import base64

# 准备图片URL
image_url = None
uploads_dir = "uploads"

if os.path.exists(uploads_dir):
    image_files = [f for f in os.listdir(uploads_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    if image_files:
        # 使用本地图片
        image_path = os.path.join(uploads_dir, image_files[0])
        with open(image_path, "rb") as img_file:
            image_base64 = base64.b64encode(img_file.read()).decode('utf-8')

        ext = os.path.splitext(image_files[0])[1].lower()
        mime_type = "image/jpeg" if ext in ['.jpg', '.jpeg'] else "image/png"
        image_url = f"data:{mime_type};base64,{image_base64}"
        print(f"使用本地图片: {image_files[0]}")

# 如果没有本地图片，使用网络图片
if not image_url:
    image_url = "https://cloudcovert-1305175928.cos.ap-guangzhou.myqcloud.com/%E5%9B%BE%E7%89%87grounding.PNG"
    print("使用网络图片")

# 运行你的代码
client = ZhipuAiClient(api_key=Config.ZHIPU_API_KEY)
response = client.chat.completions.create(
    model="glm-4.6v",
    messages=[
        {
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_url
                    }
                },
                {
                    "type": "text",
                    "text": "请描述这张图片"
                }
            ],
            "role": "user"
        }
    ],
    thinking={"type": "enabled"},
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.reasoning_content:
        print(chunk.choices[0].delta.reasoning_content, end='', flush=True)
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end='', flush=True)
"""