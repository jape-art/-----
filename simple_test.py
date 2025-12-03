import requests
import json

# 发送@音乐一下命令
def test_music_command():
    print("测试@音乐一下命令...")
    
    try:
        response = requests.post(
            'http://localhost:5000/api/send_message',
            headers={'Content-Type': 'application/json; charset=utf-8'},
            data=json.dumps({'nickname': '测试用户', 'message': '@音乐一下'})
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.json()}")
        
        # 获取服务器返回的消息
        server_msg = response.json().get('message', {}).get('message', '')
        print(f"服务器返回的消息: '{server_msg}'")
        
        # 检查是否返回了音乐卡片
        if '<div class="music-card"' in server_msg or '<div class=\'music-card\'' in server_msg:
            print("✅ 成功生成音乐卡片！")
            # 打印前100个字符查看音乐卡片内容
            print(f"音乐卡片预览: {server_msg[:100]}...")
        elif '格式错误' in server_msg:
            print("❌ 命令被识别为格式错误")
        elif '@音乐' in server_msg:
            print("❌ 音乐查询失败")
        else:
            print("❌ 其他错误")
            
    except Exception as e:
        print(f"发送请求时出错: {str(e)}")

# 测试@音乐 歌曲名称 命令
def test_specific_song():
    print("\n测试@音乐 我用什么把你留住命令...")
    
    try:
        response = requests.post(
            'http://localhost:5000/api/send_message',
            headers={'Content-Type': 'application/json; charset=utf-8'},
            data=json.dumps({'nickname': '测试用户', 'message': '@音乐 我用什么把你留住'})
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.json()}")
        
        # 获取服务器返回的消息
        server_msg = response.json().get('message', {}).get('message', '')
        
        # 检查是否返回了音乐卡片
        if '<div class="music-card"' in server_msg or '<div class=\'music-card\'' in server_msg:
            print("✅ 成功生成音乐卡片！")
        elif '<div class="music-player"' in server_msg:
            print("⚠️ 返回了旧格式的音乐播放器")
        elif '格式错误' in server_msg:
            print("❌ 命令被识别为格式错误")
        else:
            print("❌ 其他错误")
            
    except Exception as e:
        print(f"发送请求时出错: {str(e)}")

if __name__ == "__main__":
    test_music_command()
    test_specific_song()