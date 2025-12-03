import requests
import json
import time

def test_video_commands():
    """
    同时测试@视频和@小视频命令是否都正常工作
    """
    print("同时测试@视频和@小视频命令...")
    
    # 要测试的命令列表
    test_commands = ["@视频", "@小视频"]
    
    for command in test_commands:
        print(f"\n=== 测试命令: {command} ===")
        
        # 构建测试消息
        test_message = command
        
        # 发送请求到后端API
        url = "http://localhost:5000/api/send_message"
        headers = {
            "Content-Type": "application/json"
        }
        payload = {
            "nickname": "测试用户",
            "message": test_message
        }
        
        try:
            # 发送请求
            response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=10)
            
            # 检查响应状态
            if response.status_code == 200:
                result = response.json()
                print("测试成功！")
                print("响应状态:", response.status_code)
                print("响应消息:", result)
                
                # 检查是否包含视频卡片
                response_message = result.get("message", "")
                if isinstance(response_message, dict):
                    actual_message = response_message.get("message", "")
                else:
                    actual_message = response_message
                
                if "<video" in actual_message:
                    print("✓ 成功获取视频卡片")
                else:
                    print("✗ 未检测到视频相关内容")
            else:
                print("测试失败！")
                print("响应状态:", response.status_code)
                print("响应内容:", response.text)
                
        except requests.exceptions.RequestException as e:
            print("请求异常:", str(e))
        except json.JSONDecodeError as e:
            print("解析响应异常:", str(e))
        
        # 给服务器一点时间处理请求
        time.sleep(1)

if __name__ == "__main__":
    test_video_commands()