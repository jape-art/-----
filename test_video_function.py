import requests
import json
import time

def test_video_function():
    """
    测试@小视频功能是否正常工作
    """
    print("测试@小视频功能...")
    
    # 构建测试消息
    test_message = "@小视频"
    
    # 发送请求到后端API
    try:
        response = requests.post(
            "http://localhost:5000/api/send_message",
            json={
                "message": test_message,
                "nickname": "测试用户"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print("测试成功！")
            print("响应状态:", result.get("status"))
            print("响应消息:", result.get("message"))
            
            # 检查是否包含视频卡片
            response_message = result.get("message", "")
            if isinstance(response_message, dict):
                actual_message = response_message.get("message", "")
            else:
                actual_message = response_message
            
            if "<video" in actual_message:
                print("✓ 成功获取视频卡片")
                print("视频卡片HTML:")
                print(actual_message[:500] + "...")  # 只显示前500个字符
            elif "@小视频" in actual_message:
                print("✓ 小视频命令已被识别")
                print("响应内容:", actual_message)
            else:
                print("✗ 未检测到视频相关内容")
        else:
            print(f"测试失败！HTTP状态码: {response.status_code}")
            print("响应内容:", response.text)
            
    except Exception as e:
        print(f"测试发生错误: {str(e)}")

if __name__ == "__main__":
    test_video_function()