"""
图片处理辅助函数
用于处理本地和网络图片
"""

import os
import base64

def get_image_url(use_local=True):
    """
    获取图片URL（优先使用本地图片）

    Args:
        use_local (bool): 是否优先使用本地图片

    Returns:
        str: 图片URL（data:格式或网络URL）
    """
    if use_local:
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

                    # 根据文件扩展名确定MIME类型
                    ext = os.path.splitext(image_files[0])[1].lower()
                    mime_type = "image/jpeg" if ext in ['.jpg', '.jpeg'] else "image/png"

                    print(f"📁 使用本地图片: {image_files[0]}")
                    return f"data:{mime_type};base64,{image_base64}"
                except Exception as e:
                    print(f"❌ 本地图片处理失败: {e}")

    # 使用网络图片作为备选
    network_url = "https://cloudcovert-1305175928.cos.ap-guangzhou.myqcloud.com/%E5%9B%BE%E7%89%87grounding.PNG"
    print("🌐 使用网络图片")
    return network_url

def list_local_images():
    """
    列出uploads文件夹中的所有图片

    Returns:
        list: 图片文件名列表
    """
    uploads_dir = "uploads"
    if not os.path.exists(uploads_dir):
        return []

    image_files = []
    for f in os.listdir(uploads_dir):
        if f.lower().endswith(('.jpg', '.jpeg', '.png')):
            image_files.append(f)

    return image_files

def encode_image_to_base64(image_path):
    """
    将图片文件转换为base64编码

    Args:
        image_path (str): 图片文件路径

    Returns:
        str: base64编码的图片字符串
    """
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        print(f"图片编码失败: {e}")
        return None