import requests
import json

def test_single_command(command):
    """
    测试单个视频命令
    """
    print(f"测试命令: {command}")
    
    url = "http://localhost:5000/api/send_message"
    headers = {"Content-Type": "application/json"}
    payload = {
        "nickname": "测试用户",
        "message": command
    }
    
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ 测试成功！响应状态: {response.status_code}")
            
            # 检查是否包含视频卡片
            msg_obj = result.get("message", {})
            actual_msg = msg_obj.get("message", "")
            
            if "<video" in actual_msg:
                print("✓ 包含视频播放器")
            else:
                print(f"✗ 未包含视频播放器: {actual_msg}")
        else:
            print(f"✗ 测试失败！响应状态: {response.status_code}")
            print(f"响应内容: {response.text}")
    except Exception as e:
        print(f"✗ 请求异常: {str(e)}")

# 分别测试两个命令
print("=== 视频命令测试 ===")
test_single_command("@视频")
print()
test_single_command("@小视频")
print()
print("测试完成！")