# 检查app.py文件中的音乐功能代码
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 检查app.py中的音乐功能代码 ===")

# 检查@音乐一下命令处理
if "@音乐一下" in content:
    print("✅ 找到了@音乐一下命令处理代码")
    
    # 查找@音乐一下命令的具体处理位置
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if '@音乐一下' in line:
            print(f"第{i+1}行: {line.strip()}")
            # 显示上下文
            if i > 0:
                print(f"第{i}行: {lines[i-1].strip()}")
            if i < len(lines) - 1:
                print(f"第{i+2}行: {lines[i+1].strip()}")
            break
else:
    print("❌ 没有找到@音乐一下命令处理代码")

# 检查新API的使用
if "https://v2.xxapi.cn/api/kugousearch" in content:
    print("\n✅ 找到了新API的使用")
else:
    print("\n❌ 没有找到新API的使用")

# 检查旧API的使用
if "gequhai" in content:
    print("\n⚠️  找到了旧API的使用")
    # 查找旧API的位置
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'gequhai' in line:
            print(f"第{i+1}行: {line.strip()}")
else:
    print("\n✅ 没有找到旧API的使用")

# 检查音乐卡片的HTML结构
if "music-card" in content:
    print("\n✅ 找到了音乐卡片的HTML结构")
else:
    print("\n❌ 没有找到音乐卡片的HTML结构")

# 检查特殊命令列表
if "special_commands = ['@音乐一下'" in content:
    print("\n❌ @音乐一下仍然在特殊命令列表中")
else:
    print("\n✅ @音乐一下已从特殊命令列表中移除")