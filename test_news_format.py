import requests
import json

# 测试@新闻命令的新功能

def test_news_command():
    print("正在测试@新闻命令...")
    
    # 设置请求URL和数据
    url = "http://127.0.0.1:5000/api/send_message"
    data = {
        "nickname": "测试用户",
        "message": "@新闻"
    }
    
    try:
        # 发送请求
        response = requests.post(url, json=data, timeout=10)
        response.encoding = 'utf-8'
        result = response.json()
        
        print(f"请求状态码: {response.status_code}")
        print(f"响应: {result}")
        
        if result.get('success') and result.get('message'):
            response_content = result['message']['message']
            print(f"\n新闻内容: {response_content}")
            print("\n测试成功！")
            return True
        else:
            print(f"\n测试失败: {result}")
            return False
            
    except Exception as e:
        print(f"\n测试失败: {str(e)}")
        return False

if __name__ == "__main__":
    test_news_command()