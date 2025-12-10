"""
使用本地图片测试智谱AI API
读取uploads文件夹中的图片进行测试
"""

import os
import base64
from zai import ZhipuAiClient
from config import Config

def encode_image_to_base64(image_path):
    """将本地图片转换为base64编码"""
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        print(f"图片编码失败: {e}")
        return None

def test_with_local_image():
    """使用本地图片测试智谱AI"""
    print("🖼️ 开始本地图片测试")
    print("=" * 50)

    # 获取uploads文件夹中的图片
    uploads_dir = "uploads"
    if not os.path.exists(uploads_dir):
        print(f"❌ uploads文件夹不存在: {uploads_dir}")
        return False

    # 查找jpg图片
    image_files = [f for f in os.listdir(uploads_dir) if f.endswith('.jpg')]
    if not image_files:
        print("❌ uploads文件夹中没有找到jpg图片")
        return False

    print(f"📁 找到 {len(image_files)} 张图片:")
    for i, img_file in enumerate(image_files, 1):
        print(f"  {i}. {img_file}")

    # 使用第一张图片进行测试
    selected_image = image_files[0]
    image_path = os.path.join(uploads_dir, selected_image)
    print(f"\n🎯 选择图片: {selected_image}")
    print(f"📂 完整路径: {os.path.abspath(image_path)}")

    try:
        # 初始化客户端
        client = ZhipuAiClient(api_key=Config.ZHIPU_API_KEY)
        print("✅ 客户端初始化成功")

        # 编码图片
        print("🔄 正在编码图片...")
        image_base64 = encode_image_to_base64(image_path)
        if not image_base64:
            print("❌ 图片编码失败")
            return False

        print(f"✅ 图片编码成功，大小: {len(image_base64)} 字符")

        # 创建数学题目分析请求
        print("\n🧮 开始数学题目分析...")
        response = client.chat.completions.create(
            model="glm-4.6v",
            messages=[
                {
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        },
                        {
                            "type": "text",
                            "text": "请仔细分析这张图片中的数学题目，并按以下格式回答：\n1. 题目理解：描述题目内容\n2. 解题步骤：详细的解题过程\n3. 最终答案：准确的答案"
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

        # 处理流式响应
        print("\n🌊 接收AI响应:")
        print("-" * 30)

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
                print(f"💭 {delta.reasoning_content}", end='', flush=True)

            # 处理回答内容
            if hasattr(delta, 'content') and delta.content:
                answer_text += delta.content
                print(f"📝 {delta.content}", end='', flush=True)

            # 限制最大块数
            if chunk_count > 100:
                print("\n⚠️ 达到最大块数限制")
                break

        print(f"\n\n✅ 测试完成!")
        print(f"📊 处理了 {chunk_count} 个数据块")
        print(f"🧠 思考内容长度: {len(reasoning_text)} 字符")
        print(f"💬 回答内容长度: {len(answer_text)} 字符")

        if answer_text:
            print(f"\n📄 完整回答:")
            print("=" * 50)
            print(answer_text)
            print("=" * 50)
            return True
        else:
            print("❌ 未获取到回答内容")
            return False

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_all_images():
    """测试uploads文件夹中的所有图片"""
    uploads_dir = "uploads"
    if not os.path.exists(uploads_dir):
        print(f"❌ uploads文件夹不存在")
        return

    image_files = [f for f in os.listdir(uploads_dir) if f.endswith('.jpg')]
    print(f"🎯 开始测试所有 {len(image_files)} 张图片")

    success_count = 0
    for i, image_file in enumerate(image_files, 1):
        print(f"\n{'='*60}")
        print(f"测试 {i}/{len(image_files)}: {image_file}")
        print(f"{'='*60}")

        image_path = os.path.join(uploads_dir, image_file)

        # 简单测试（非流式）
        try:
            client = ZhipuAiClient(api_key=Config.ZHIPU_API_KEY)
            image_base64 = encode_image_to_base64(image_path)

            if image_base64:
                response = client.chat.completions.create(
                    model="glm-4.6v",
                    messages=[
                        {
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{image_base64}"
                                    }
                                },
                                {
                                    "type": "text",
                                    "text": "简要描述这张图片中的数学题目"
                                }
                            ],
                            "role": "user"
                        }
                    ],
                    stream=False,
                    max_tokens=200
                )

                if response and response.choices:
                    content = response.choices[0].message.content
                    print(f"✅ {image_file} 测试成功")
                    print(f"📝 {content[:100]}...")
                    success_count += 1
                else:
                    print(f"❌ {image_file} 无响应")
            else:
                print(f"❌ {image_file} 图片编码失败")

        except Exception as e:
            print(f"❌ {image_file} 测试失败: {str(e)}")

    print(f"\n📊 测试总结: {success_count}/{len(image_files)} 张图片测试成功")

if __name__ == "__main__":
    print("🚀 本地图片测试启动")

    # 测试单张图片（详细测试）
    success = test_with_local_image()

    if success:
        # 测试所有图片（简单测试）
        test_all_images()
    else:
        print("\n❌ 基础测试失败，跳过批量测试")