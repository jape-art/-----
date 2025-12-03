# 佩佩聊天室

一个基于Flask的实时聊天室应用，支持多服务器配置、AI聊天、表情选择和快捷命令等功能。

## 项目概述

佩佩聊天室是一个简单易用的Web聊天室应用，使用Flask框架开发，支持以下核心功能：

- 用户登录和身份验证
- 实时消息发送与接收
- 在线用户列表显示
- AI聊天机器人集成（@成小理）
- 表情选择器
- 快捷命令支持
- 聊天历史记录
- 多服务器配置（本地/测试/公网）
- 内网穿透支持

## 技术栈

### 后端
- **Python 3** - 主要开发语言
- **Flask** - Web框架
- **requests** - HTTP请求库
- **beautifulsoup4** - HTML解析库

### 前端
- **HTML5** - 页面结构
- **CSS3** - 样式设计
- **JavaScript** - 交互逻辑
- **jQuery 3.7.1** - DOM操作和AJAX请求
- **Font Awesome** - 图标库

## 项目结构

```
├── app.py                  # 主应用文件
├── config/                 # 配置文件目录
│   └── config.json        # 服务器配置
├── requirements.txt        # 项目依赖
├── static/                 # 静态资源
│   ├── css/
│   │   └── style.css      # 样式文件
│   └── js/
│       └── jquery-3.7.1.min.js  # jQuery库
├── templates/              # HTML模板
│   ├── chat.html          # 聊天室页面
│   └── login.html         # 登录页面
├── test_music.py          # 音乐功能测试脚本
└── xiaomiqiu_client/      # 内网穿透客户端
    ├── android_arm64/     # Android ARM64客户端
    ├── darwin_amd64/      # macOS Intel客户端
    ├── darwin_arm64/      # macOS Apple Silicon客户端
    ├── linux_*/           # Linux各平台客户端
    └── windows_*/         # Windows各平台客户端
```

## 安装与启动

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置服务器

编辑 `config/config.json` 文件，配置服务器列表：

```json
{
    "servers": [
        {"name": "本地服务器", "url": "ws://localhost:5000/chat"},
        {"name": "测试服务器", "url": "ws://test-server:5000/chat"},
        {"name": "公网服务器", "url": "http://your-public-url/chat"}
    ]
}
```

### 3. 启动应用

```bash
python app.py
```

应用将启动在 `http://localhost:5000` 和 `http://0.0.0.0:5000`（允许外部访问）。

## 使用说明

### 登录
1. 访问应用地址
2. 输入昵称
3. 选择服务器（默认使用本地服务器）
4. 输入密码：`123456`
5. 点击登录进入聊天室

### 聊天室功能

- **发送消息**：在输入框中输入消息，点击发送按钮或按Enter键
- **选择表情**：点击表情按钮打开表情选择器，点击表情即可插入
- **快捷命令**：使用底部的快捷命令按钮快速发送指令
  - `@成小理` - 调用AI聊天机器人
  - `@音乐` - 音乐相关功能
  - `@电影` - 电影相关功能
  - `@天气` - 天气查询
  - `@新闻` - 新闻查询
  - `@视频` - 小视频功能
- **查看历史**：点击历史按钮查看聊天历史
- **退出登录**：点击右上角的退出按钮

## API接口

### GET /api/servers
获取服务器列表

### POST /api/send_message
发送消息

**参数**：
- `nickname`：用户昵称
- `message`：消息内容

### GET /api/get_messages
获取消息列表

### GET /api/get_online_users
获取在线用户列表

### POST /api/logout
用户退出登录

### GET /api/ai_chat_stream
AI聊天流（SSE）

**参数**：
- `message`：用户消息
- `nickname`：用户昵称

### GET /api/get_history
获取聊天历史记录

## 内网穿透配置

项目集成了小米球内网穿透客户端，用于将本地服务暴露到公网。

### 配置方法

1. 进入对应平台的客户端目录（如 `xiaomiqiu_client/windows_amd64/`）
2. 编辑 `xiaomiqiu.conf` 文件：
   ```
   server_addr = ngrok.xiaomiqiu123.top:56561
   auth_token = 3eb215c917b4479eb78ea5e144f0c3c2
   ```
3. 运行客户端：`xiaomiqiu.exe` 或 `./xiaomiqiu_start.sh`

### 公网服务器配置

1. 使用内网穿透获取公网地址（如 `http://your-subdomain.ngrok.xiaomiqiu123.top`）
2. 更新 `config/config.json` 中的公网服务器URL
3. 重启应用使配置生效

## 开发指南

### 功能扩展

1. **添加新的快捷命令**：
   - 在 `templates/chat.html` 中添加新的快捷命令按钮
   - 在 `app.py` 中添加对应的处理逻辑

2. **集成新的AI功能**：
   - 修改 `call_ai_api` 函数添加新的AI接口调用
   - 在 `ai_chat_stream` 中处理流式响应

3. **添加新的服务器类型**：
   - 在 `config/config.json` 中添加新的服务器配置
   - 确保前端能够正确处理新的服务器类型

### 性能优化

- 当前使用轮询方式模拟实时通信，可考虑替换为真正的WebSocket
- 聊天历史记录可考虑使用数据库存储
- AI API调用使用了线程池，可根据需要调整最大工作线程数

### 安全性考虑

- 目前密码硬编码为 `123456`，生产环境中应使用更安全的身份验证机制
- 未实现消息加密，生产环境中应考虑使用HTTPS
- 用户会话管理使用了Flask的session机制，可考虑使用更安全的会话存储

## 测试

### 基本功能测试

```bash
# 测试消息发送
curl -X POST http://localhost:5000/api/send_message \
  -H "Content-Type: application/json" \
  -d '{"nickname": "测试用户", "message": "Hello World"}'

# 获取服务器列表
curl http://localhost:5000/api/servers

# 获取在线用户
curl http://localhost:5000/api/get_online_users

# 获取消息
curl http://localhost:5000/api/get_messages
```

### 音乐功能测试

```bash
python test_music.py
```

## 依赖管理

项目依赖列表在 `requirements.txt` 文件中：

```
Flask
requests
beautifulsoup4
```

安装依赖：

```bash
pip install -r requirements.txt
```

## 注意事项

1. 确保配置文件 `config/config.json` 存在且格式正确
2. 启动前请确保所有依赖已正确安装
3. 内网穿透客户端需要正确配置服务器地址和认证令牌
4. 公网服务器配置需要与内网穿透客户端保持一致
5. 当前应用使用开发服务器，生产环境应使用WSGI服务器（如gunicorn）

## 许可证

MIT License

## 更新日志

- 初始版本：支持基本聊天功能和多服务器配置
- v1.1：添加AI聊天机器人和快捷命令
- v1.2：集成表情选择器和聊天历史记录
- v1.3：添加内网穿透支持和公网服务器配置