# 检查app.py文件中@新闻命令的处理代码
with open('d:\\佩佩聊天室\\app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 查找@新闻命令的处理代码
found = False
for i, line in enumerate(lines, 1):
    if '@新闻' in line:
        print(f"找到@新闻命令处理代码，行号: {i}")
        # 打印上下文（前后20行）
        start = max(0, i-20)
        end = min(len(lines), i+20)
        for j in range(start, end):
            print(f"{j+1:4d}: {lines[j].rstrip()}")
        found = True
        break

if not found:
    print("未找到@新闻命令处理代码")