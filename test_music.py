import requests
import json

# 发送@音乐消息
url = 'http://localhost:5000/api/send_message'
headers = {'Content-Type': 'application/json'}
data = {
    'nickname': '测试用户',
    'message': '@音乐 我爱北京天安门'
}

response = requests.post(url, headers=headers, data=json.dumps(data))
print('发送消息响应：')
print(response.json())

# 获取聊天历史
url = 'http://localhost:5000/api/get_messages'
response = requests.get(url)
messages = response.json()['messages']
print('\n聊天历史：')
for msg in messages:
    print(f"{msg['nickname']} ({msg['time']}): {msg['message']}")