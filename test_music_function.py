import requests
import json

# 测试音乐功能
def test_music_functionality():
    # 发送@音乐一下命令
    print("发送@音乐一下命令...")
    response = requests.post(
        'http://localhost:5000/api/send_message',
        headers={'Content-Type': 'application/json; charset=utf-8'},
        data=json.dumps({'nickname': '测试用户', 'message': '@音乐一下'})
    )
    print(f"发送响应状态码: {response.status_code}")
    print(f"发送响应内容: {response.json()}")
    
    # 获取聊天消息
    print("\n获取聊天消息...")
    messages_response = requests.get('http://localhost:5000/api/get_messages')
    messages = messages_response.json().get('messages', [])
    
    # 查找最新的消息，特别是音乐卡片
    latest_messages = messages[-5:]
    print(f"\n最新5条消息:")
    for i, msg in enumerate(latest_messages):
        print(f"消息 {i+1}:")
        print(f"  昵称: {msg.get('nickname', '')}")
        print(f"  时间: {msg.get('time', '')}")
        print(f"  内容类型: {'AI消息' if msg.get('is_ai') else '普通消息'}")
        message_content = msg.get('message', '')
        music_card_tag = '<div class="music-card"'
        print(f"  内容包含音乐卡片: {music_card_tag in message_content}")
        if '<div class="music-card"' in message_content:
            print(f"  音乐卡片内容: {message_content[:200]}...")
        else:
            print(f"  内容: {message_content}")
        print()

if __name__ == "__main__":
    test_music_functionality()