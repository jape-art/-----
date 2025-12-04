import requests
import json

# 测试天气命令
def test_weather_command():
    url = "http://127.0.0.1:5000/api/send_message"
    
    # 模拟登录（如果需要的话）
    login_url = "http://127.0.0.1:5000/api/login"
    login_data = {
        "nickname": "test_user",
        "password": "123456"  # 假设默认密码是123456
    }
    
    # 创建一个会话来保持登录状态
    session = requests.Session()
    login_response = session.post(login_url, json=login_data)
    print(f"Login status code: {login_response.status_code}")
    
    # 发送天气命令
    weather_data = {
        "nickname": "test_user",
        "message": "@天气 北京"
    }
    
    response = session.post(url, json=weather_data)
    print(f"Response status code: {response.status_code}")
    
    try:
        result = response.json()
        print(f"Response JSON: {json.dumps(result, ensure_ascii=False, indent=2)}")
        
        # 检查是否成功
        if result.get("success", False):
            print("\n✅ Weather command sent successfully!")
            
            # 获取消息历史以查看响应
            history_url = "http://127.0.0.1:5000/api/get_messages"
            history_response = session.get(history_url)
            if history_response.status_code == 200:
                history = history_response.json()
                print("\nMessage history:")
                for msg in history.get("messages", []):
                    if "@天气" in msg.get("message", "") or "weather-container" in msg.get("message", ""):
                        print(f"\nMessage from {msg.get('nickname')}:")
                        print(f"Content: {msg.get('message', '')}")
    except Exception as e:
        print(f"Error parsing response: {e}")
        print(f"Response content: {response.text}")

if __name__ == "__main__":
    test_weather_command()