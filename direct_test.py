import requests
import json

# 直接调用send_message API测试@新闻命令
url = 'http://127.0.0.1:5000/api/send_message'
headers = {
    'Content-Type': 'application/json'
}
data = {
    'nickname': '测试用户',
    'message': '@新闻'
}

response = requests.post(url, headers=headers, data=json.dumps(data))
result = response.json()

print('响应结果:', json.dumps(result, ensure_ascii=False, indent=2))
print('\n新闻内容:', result.get('data', {}).get('message', ''))