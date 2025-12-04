# 检查app.py文件中的@新闻命令处理代码
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

print("=== 检查app.py中的@新闻命令处理代码 ===")

# 查找@新闻命令的所有处理位置
lines = content.split('\n')
for i, line in enumerate(lines):
    if '@新闻' in line:
        print(f"第{i+1}行: {line.strip()}")
        # 显示上下文
        start = max(0, i-5)
        end = min(len(lines), i+20)
        for j in range(start, end):
            if j == i:
                print(f"  >> {j+1}: {lines[j]}")
            else:
                print(f"     {j+1}: {lines[j]}")
        print("\n" + "="*50 + "\n")
