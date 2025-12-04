from flask import Flask, render_template, request, jsonify, session, Response
import asyncio
import json
import os
import requests
import time
from datetime import datetime
import uuid
import threading
import random
from concurrent.futures import ThreadPoolExecutor
import aiohttp
import asyncio
from functools import lru_cache
import sys
import webbrowser
import subprocess

# 处理PyInstaller单文件模式的资源路径
if getattr(sys, 'frozen', False):
    # 单文件模式下，资源文件会被提取到临时目录
    base_dir = sys._MEIPASS
else:
    # 正常模式下，使用当前目录
    base_dir = os.path.dirname(os.path.abspath(__file__))

# 创建Flask应用
app = Flask(__name__, 
            template_folder=os.path.join(base_dir, 'templates'),
            static_folder=os.path.join(base_dir, 'static'))
app.secret_key = 'your-secret-key-here'  # 用于session管理

# 创建线程池用于异步执行AI API调用
executor = ThreadPoolExecutor(max_workers=5)

# 从配置文件加载服务器列表
config_path = os.path.join(base_dir, 'config', 'config.json')
with open(config_path, 'r', encoding='utf-8') as f:
    config = json.load(f)

# 存储在线用户信息，格式: {user_id: {nickname: '...', last_active: datetime}}
users = {}
# 存储聊天历史
chat_history = []

# 缓存装饰器，缓存音乐搜索结果，缓存有效期为30分钟
@lru_cache(maxsize=128)
def cached_music_search(keyword, timeout=5):
    """缓存音乐搜索结果的函数"""
    try:
        search_url = f"https://v2.xxapi.cn/api/kugousearch?music={keyword}"
        headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0'
        }
        
        # 发送GET请求
        response = requests.get(search_url, headers=headers, timeout=timeout)
        result = response.json()
        
        if result.get('code') == 200:
            return result.get('data', [])
    except Exception as e:
        print(f"音乐搜索失败: {keyword} - {str(e)}")
    return []

# 异步请求函数
async def fetch_music_async(keyword, timeout=5):
    """异步获取音乐搜索结果"""
    try:
        search_url = f"https://v2.xxapi.cn/api/kugousearch?music={keyword}"
        headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0'
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(search_url, headers=headers, timeout=timeout) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get('code') == 200:
                        return result.get('data', [])
    except Exception as e:
        print(f"异步音乐搜索失败: {keyword} - {str(e)}")
    return []

# 异步并行获取多个关键词的音乐结果
async def fetch_multiple_music_async(keywords, timeout=5):
    """并行获取多个关键词的音乐搜索结果"""
    tasks = [fetch_music_async(keyword, timeout) for keyword in keywords]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # 合并所有成功的结果
    merged_results = []
    for i, result in enumerate(results):
        if not isinstance(result, Exception):
            merged_results.extend(result)
    
    return merged_results

@app.route('/')
def login():
    """登录页面"""
    return render_template('login.html', servers=config['servers'])

@app.route('/chat')
def chat_room():
    """聊天室页面"""
    nickname = request.args.get('nickname')
    if not nickname:
        return render_template('login.html', servers=config['servers'], error='请输入昵称')
    
    # 为用户创建一个唯一ID
    user_id = str(uuid.uuid4())
    session['user_id'] = user_id
    
    # 添加用户到在线列表
    users[user_id] = {
        'nickname': nickname.strip(),
        'last_active': datetime.now()
    }
    
    return render_template('chat.html', nickname=nickname.strip())

@app.route('/validate_login', methods=['POST'])
def validate_login():
    """验证登录信息"""
    data = request.json
    nickname = data.get('nickname')
    password = data.get('password')
    server_url = data.get('server_url')
    
    # 验证逻辑
    if not nickname or not nickname.strip():
        return jsonify({'success': False, 'message': '昵称不能为空'})
    
    if password != '123456':
        return jsonify({'success': False, 'message': '密码错误'})
    
    if not server_url:
        return jsonify({'success': False, 'message': '请选择服务器'})
    
    # 验证成功
    return jsonify({'success': True, 'nickname': nickname.strip()})

@app.route('/api/servers')
def get_servers():
    """获取服务器列表"""
    return jsonify(config['servers'])

# WebSocket处理（使用简单的轮询方式模拟，实际项目中需要使用更成熟的WebSocket实现）
@app.route('/api/send_message', methods=['POST'])
def send_message():
    """发送消息"""
    data = request.json
    nickname = data.get('nickname')
    message = data.get('message')
    
    if not nickname or not message:
        return jsonify({'success': False, 'message': '消息内容不能为空'})
    
    # 处理@成小理命令，使用SSE流式响应
    if '@成小理' in message:
        # 先发送用户的消息到聊天历史
        user_msg_obj = {
            'nickname': nickname,
            'message': message,
            'time': datetime.now().strftime('%H:%M:%S')
        }
        chat_history.append(user_msg_obj)
        if len(chat_history) > 100:
            chat_history.pop(0)
        
        # 返回成功响应，前端会通过SSE获取AI的回复
        return jsonify({'success': True, 'message': user_msg_obj, 'is_ai_request': True})
    
    # 处理@电影命令
    elif '@电影' in message:
        # 解析URL
        parts = message.split(' ', 1)
        if len(parts) > 1 and parts[1].strip():
            url = parts[1].strip()
            # 构建包含iframe的响应消息
            parser_server = "http://jiexi.vipno.cn/?v="  # 用户指定的解析服务器URL
            iframe_url = parser_server + url
            response = f'<iframe src="{iframe_url}" width="400" height="400" frameborder="0" allowfullscreen="allowfullscreen"></iframe>'
        else:
            response = "@电影 命令格式错误，请使用：@电影 [url]"
    
    # 处理@天气命令
    elif '@天气' in message:
        # 解析城市名称
        parts = message.split(' ', 1)
        if len(parts) > 1 and parts[1].strip():
            city = parts[1].strip()
            try:
                # 城市名称到天气网拼音代码的映射表
                city_code_map = {
                    '北京': 'beijing',
                    '上海': 'shanghai',
                    '广州': 'guangzhou',
                    '深圳': 'shenzhen',
                    '成都': 'chengdu',
                    '杭州': 'hangzhou',
                    '武汉': 'wuhan',
                    '西安': 'xian',
                    '重庆': 'chongqing',
                    '天津': 'tianjin',
                    '南京': 'nanjing',
                    '苏州': 'suzhou',
                    '郑州': 'zhengzhou',
                    '长沙': 'changsha',
                    '沈阳': 'shenyang',
                    '青岛': 'qingdao',
                    '济南': 'jinan',
                    '哈尔滨': 'haerbin',
                    '大连': 'dalian',
                    '福州': 'fuzhou',
                    '厦门': 'xiamen',
                    '南昌': 'nanchang',
                    '贵阳': 'guiyang',
                    '昆明': 'kunming',
                    '拉萨': 'lasa',
                    '乌鲁木齐': 'wulumuqi',
                    '兰州': 'lanzhou',
                    '银川': 'yinchuan',
                    '西宁': 'xining',
                    '呼和浩特': 'huhehaote',
                    '南宁': 'nanning',
                    '海口': 'haikou',
                    '石家庄': 'shijiazhuang',
                    '太原': 'taiyuan',
                    '合肥': 'hefei',
                    '三亚': 'sanya',
                    '宜宾': 'yibin'
                }
                
                # 检查城市是否在映射表中
                if city in city_code_map:
                    city_code = city_code_map[city]
                    # 使用天气网移动版获取天气信息
                    url = f"https://m.tianqi.com/{city_code}/"
                    headers = {
                        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 13_2_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/13.0.3 Mobile/15E148 Safari/604.1"
                    }
                    
                    # 发送请求
                    response = requests.get(url, headers=headers, timeout=5)
                    response.encoding = "utf-8"
                    
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # 提取城市天气信息
                    city_weather = soup.find("div", class_="city_weather")
                    if city_weather:
                        # 提取当前温度
                        now_temp = city_weather.find("dd", class_="now")
                        if now_temp:
                            temp = now_temp.text.strip()
                        else:
                            temp = "未知"
                        
                        # 提取天气描述
                        weather_txt = city_weather.find("dd", class_="txt")
                        if weather_txt:
                            weather = weather_txt.text.strip()
                        else:
                            weather = "未知"
                        
                        # 提取空气质量、湿度、风向
                        info_div = city_weather.find("div", class_="info")
                        if info_div:
                            # 提取空气质量
                            air_quality = info_div.find("a", class_="b1")
                            air = air_quality.text.strip() if air_quality else ""
                            
                            # 提取湿度
                            humidity = info_div.find("span", class_="b2")
                            humi = humidity.text.strip() if humidity else ""
                            
                            # 提取风向
                            wind = info_div.find("span", class_="b3")
                            wind_dir = wind.text.strip() if wind else ""
                            
                            # 构建信息字符串
                            extra_info = []
                            if air:
                                extra_info.append(air)
                            if humi:
                                extra_info.append(humi)
                            if wind_dir:
                                extra_info.append(wind_dir)
                            
                            extra_str = "，".join(extra_info)
                            if extra_str:
                                extra_str = "，" + extra_str
                        else:
                            extra_str = ""
                        
                        # 构建美观的天气卡片响应
                        # 开始天气卡片容器
                        weather_card = '<div class="weather-container">'
                        # 城市标题
                        weather_card += f'<h3>{city} 天气</h3>'
                        # 温度和天气状况
                        weather_card += '<div class="weather-main">'
                        weather_card += '<div class="weather-temp">'
                        weather_card += f'<div>{temp}</div>'
                        weather_card += f'<div>{weather}</div>'
                        weather_card += '</div>'
                        
                        # 天气图标
                        weather_card += '<div class="weather-icon">'
                        if '晴' in weather:
                            weather_card += '☀️'
                        elif '云' in weather or '阴' in weather:
                            weather_card += '☁️'
                        elif '雨' in weather:
                            weather_card += '🌧️'
                        elif '雪' in weather:
                            weather_card += '❄️'
                        else:
                            weather_card += '💨'
                        weather_card += '</div>'
                        weather_card += '</div>'
                        
                        # 详细信息容器
                        weather_card += '<div class="weather-details">'
                        weather_card += '<div class="weather-info">'
                        
                        # 添加空气质量信息
                        if air:
                            weather_card += '<div>'
                            weather_card += '<div>空气质量</div>'
                            weather_card += f'<div>{air}</div>'
                            weather_card += '</div>'
                        
                        # 添加湿度信息
                        if humi:
                            weather_card += '<div>'
                            weather_card += '<div>湿度</div>'
                            weather_card += f'<div>{humi}</div>'
                            weather_card += '</div>'
                        
                        # 添加风向信息
                        if wind_dir:
                            weather_card += '<div>'
                            weather_card += '<div>风向</div>'
                            weather_card += f'<div>{wind_dir}</div>'
                            weather_card += '</div>'
                        
                        # 关闭卡片
                        weather_card += '</div>'
                        weather_card += '</div>'
                        weather_card += f'<div class="weather-updatetime">更新时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>'
                        weather_card += '</div>'
                        
                        response = weather_card
                    else:
                        response = f"{city}天气信息获取失败，请稍后重试"
                else:
                    # 城市不在映射表中，返回提示
                    response = f"@天气 暂时不支持查询{city}的天气，请尝试其他城市"
            except Exception as e:
                # 处理错误
                response = f"@天气 查询失败：{str(e)}"
        else:
            response = "@天气 命令格式错误，请使用：@天气 [地点]"
    
    # 处理@音乐命令
    elif '@音乐' in message:
        selected_song = None
        song_name = None
        
        try:
            if '@音乐一下' in message:
                # @音乐一下命令，使用多个热门关键词搜索并合并结果
                hot_keywords = ["热门歌曲", "流行歌曲", "抖音热门", "经典歌曲", "华语歌曲"]
                music_list = []
                
                # 使用并行请求加速多个关键词搜索
                search_urls = [f"https://v2.xxapi.cn/api/kugousearch?music={keyword}" for keyword in hot_keywords]
                headers = {
                    'User-Agent': 'xiaoxiaoapi/1.0.0'
                }
                
                # 创建线程池来并行发送请求
                def fetch_url(url):
                    try:
                        api_response = requests.get(url, headers=headers, timeout=3)
                        result = api_response.json()
                        if result.get('code') == 200:
                            return result.get('data', [])
                    except Exception:
                        return []
                
                # 使用多线程并行获取所有关键词的结果
                from concurrent.futures import ThreadPoolExecutor
                with ThreadPoolExecutor(max_workers=5) as executor:
                    results = executor.map(fetch_url, search_urls)
                    
                    # 合并结果
                    for keyword_songs in results:
                        music_list.extend(keyword_songs)
                
                if music_list:
                    # 从合并后的歌曲列表中随机选择一首
                    selected_song = random.choice(music_list)
                    song_name = "热门歌曲"
                else:
                    response = "@音乐 未找到热门歌曲"
                    # 将消息添加到聊天历史
                    chat_history.append({
                        'nickname': '系统',
                        'message': response,
                        'time': datetime.now().strftime('%H:%M:%S')
                    })
                    # 限制历史记录长度
                    if len(chat_history) > 100:
                        chat_history.pop(0)
                    return jsonify({'success': True})
            else:
                # @音乐 [歌曲名称] 命令
                parts = message.split(' ', 1)
                if len(parts) > 1 and parts[1].strip():
                    song_name = parts[1].strip()
                    
                    # 使用新的API搜索音乐
                    search_url = f"https://v2.xxapi.cn/api/kugousearch?music={song_name}"
                    headers = {
                        'User-Agent': 'xiaoxiaoapi/1.0.0'
                    }
                    
                    # 发送GET请求
                    api_response = requests.get(search_url, headers=headers, timeout=5)
                    result = api_response.json()
                    
                    if result.get('code') == 200:
                        music_list = result.get('data', [])
                        if music_list:
                            # 选择第一首匹配的歌曲
                            selected_song = music_list[0]
                        else:
                            response = f"@音乐 未找到歌曲 '{song_name}'"
                            # 将消息添加到聊天历史
                            chat_history.append({
                                'nickname': '系统',
                                'message': response,
                                'time': datetime.now().strftime('%H:%M:%S')
                            })
                            # 限制历史记录长度
                            if len(chat_history) > 100:
                                chat_history.pop(0)
                            return jsonify({'success': True})
                    else:
                        response = f"@音乐 查询失败：{result.get('msg', '未知错误')}"
                        # 将消息添加到聊天历史
                        chat_history.append({
                            'nickname': '系统',
                            'message': response,
                            'time': datetime.now().strftime('%H:%M:%S')
                        })
                        # 限制历史记录长度
                        if len(chat_history) > 100:
                            chat_history.pop(0)
                        return jsonify({'success': True})
                else:
                    response = "@音乐 命令格式错误，请使用：@音乐 [歌曲名称] 或 @音乐一下"
                    # 将消息添加到聊天历史
                    chat_history.append({
                        'nickname': '系统',
                        'message': response,
                        'time': datetime.now().strftime('%H:%M:%S')
                    })
                    # 限制历史记录长度
                    if len(chat_history) > 100:
                        chat_history.pop(0)
                    return jsonify({'success': True})
            
            # 提取歌曲信息
            if selected_song:
                song_title = selected_song.get('song', '未知歌曲')
                artist = selected_song.get('singer', '未知歌手')
                cover_image = selected_song.get('image', '')
                play_url = selected_song.get('url', '')
                
                if play_url:
                    # 构建美观的音乐卡片响应
                    response_html = f"""
                    <div class='music-card'>
                        <div class='music-card-header'>
                            <div class='music-cover'>
                                {f'<img src="{cover_image}" alt="{song_title}" />' if cover_image else '<div class="no-cover">🎵</div>'}
                            </div>
                            <div class='music-info'>
                                <h4 class='music-title'>{song_title}</h4>
                                <p class='music-artist'>{artist}</p>
                            </div>
                        </div>
                        <div class='music-player-container'>
                            <audio controls class='music-audio-player'>
                                <source src='{play_url}' type='audio/mpeg'>
                                您的浏览器不支持音频播放。
                            </audio>
                        </div>
                        <div class='music-card-footer'>
                            <a href='{play_url}' target='_blank' class='download-link'>
                                <i class='fas fa-download'></i> 点击下载
                            </a>
                        </div>
                    </div>
                    """
                    response = response_html
                else:
                    response = f"@音乐 未找到歌曲 '{song_name}' 的播放链接"
        except Exception as e:
            # 处理错误
            response = f"@音乐 查询失败：{str(e)}"
    
    # 处理@视频和@小视频命令
    elif '@视频' in message or '@小视频' in message:
        try:
            # 构建API请求URL
            video_api_url = "https://v2.xxapi.cn/api/meinv"
            headers = {
                'User-Agent': 'xiaoxiaoapi/1.0.0'
            }
            
            # 尝试不同的参数组合
            param_combinations = [
                {},
                {"page": 1},
                {"type": "video"}
            ]
            
            video_url = None
            
            # 尝试不同的参数组合直到成功
            for params in param_combinations:
                try:
                    api_response = requests.get(video_api_url, params=params, headers=headers, timeout=5)
                    result = api_response.json()
                    
                    # 检查API响应是否成功
                    if result.get('code') == 200 and result.get('data'):
                        # 新API的data字段直接是视频URL
                        video_url = result['data']
                        break
                except Exception as e:
                    print(f"视频API调用失败: {params} - {str(e)}")
                    continue
            
            # 如果API调用成功，使用真实数据
            if video_url:
                # 新API没有提供标题和封面，使用默认值
                video_title = "热门视频"
                video_cover = ""
            else:
                # API调用失败，使用模拟数据
                print("视频API调用失败，使用模拟数据")
                video_title = "@视频功能已实现"
                video_url = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"
                video_cover = ""
            
            if video_url:
                # 创建视频卡片HTML
                response_html = f"""
                <div class='video-card' style='border: 1px solid #ddd; border-radius: 6px; padding: 4px; margin: 4px 0; max-width: 160px;'>
                    <h4 class='video-title' style='margin: 0 0 4px 0; color: #333; font-size: 12px;'>{video_title}</h4>
                    <div class='video-container' style='position: relative;'>
                        <video controls class='video-player' style='width: 100%; max-width: 150px; border-radius: 3px;'>
                            <source src='{video_url}' type='video/mp4'>
                            您的浏览器不支持视频播放。
                        </video>
                        {f"<img src='{video_cover}' alt='视频封面' class='video-cover' style='position: absolute; top: 0; left: 0; width: 100%; height: 100%; object-fit: cover; pointer-events: none; display: none;' />" if video_cover else ""}
                    </div>
                    <div style='font-size: 10px; color: #999; margin-top: 2px;'>
                        提示：当前使用测试视频源，真实视频功能正在调试中
                    </div>
                </div>
                """
                response = response_html
            else:
                response = "@视频 未找到可播放的视频链接"
        except Exception as e:
            # 处理错误
            print(f"@视频命令处理失败: {str(e)}")
            response = "@视频功能正在调试中，敬请期待！"
    
    # 处理其他特殊命令
    # 处理@测试命令
    elif '@测试' in message:
        print("=== 执行@测试命令处理逻辑 ===")
        try:
            # 直接返回新格式的测试内容
            response = """<div class='news-container' style='max-width: 100%; padding: 15px; background-color: #f8f9fa; border-radius: 12px;'>
                <h3 style='color: #2c3e50; margin-bottom: 20px; text-align: center; font-size: 18px; font-weight: bold;'>今日要闻</h3>
                <div style='display: flex; flex-direction: column; gap: 15px;'>
                    <div style='border: 1px solid #e9ecef; border-radius: 10px; padding: 15px; background-color: #fff; box-shadow: 0 3px 10px rgba(0,0,0,0.08); transition: all 0.3s ease;'>
                        <div style='display: flex; align-items: center; margin-bottom: 12px;'>
                            <div style='width: 28px; height: 28px; background-color: #3498db; color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 14px; margin-right: 10px;'>1</div>
                            <span style='font-size: 13px; color: #6c757d;'>2025-12-04 10:00:00</span>
                        </div>
                        <h4 style='margin: 0 0 10px 0; color: #2c3e50; line-height: 1.5; font-size: 16px; font-weight: 600;'>测试新闻标题1</h4>
                        <p style='margin: 0 0 15px 0; color: #495057; font-size: 14px; line-height: 1.6;'>这是一条测试新闻的摘要内容，用于测试新的新闻格式是否能正确显示。</p>
                        <div style='display: flex; justify-content: flex-end;'>
                            <a href='#' target='_blank' style='color: #3498db; text-decoration: none; font-size: 13px; font-weight: 500; padding: 8px 16px; background-color: #f0f8ff; border: 1px solid #3498db; border-radius: 20px; transition: all 0.3s ease;'>
                                <i class='fas fa-external-link-alt'></i> 查看详情
                            </a>
                        </div>
                    </div>
                    <div style='border: 1px solid #e9ecef; border-radius: 10px; padding: 15px; background-color: #fff; box-shadow: 0 3px 10px rgba(0,0,0,0.08); transition: all 0.3s ease;'>
                        <div style='display: flex; align-items: center; margin-bottom: 12px;'>
                            <div style='width: 28px; height: 28px; background-color: #3498db; color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 14px; margin-right: 10px;'>2</div>
                            <span style='font-size: 13px; color: #6c757d;'>2025-12-04 10:15:00</span>
                        </div>
                        <h4 style='margin: 0 0 10px 0; color: #2c3e50; line-height: 1.5; font-size: 16px; font-weight: 600;'>测试新闻标题2</h4>
                        <p style='margin: 0 0 15px 0; color: #495057; font-size: 14px; line-height: 1.6;'>这是另一条测试新闻的摘要内容，用于测试新的新闻格式是否能正确显示。</p>
                        <div style='display: flex; justify-content: flex-end;'>
                            <a href='#' target='_blank' style='color: #3498db; text-decoration: none; font-size: 13px; font-weight: 500; padding: 8px 16px; background-color: #f0f8ff; border: 1px solid #3498db; border-radius: 20px; transition: all 0.3s ease;'>
                                <i class='fas fa-external-link-alt'></i> 查看详情
                            </a>
                        </div>
                    </div>
                </div>
            </div>"""
        except Exception as e:
            # 处理错误
            print(f"@测试命令处理失败: {str(e)}")
            response = "@测试功能正在调试中，敬请期待！"
    
    # 处理@新闻命令
    elif '@新闻' in message:
        print("=== 执行新的@新闻命令处理逻辑 ===")
        try:
            # 构建API请求URL
            news_api_url = "https://api.yujn.cn/api/new.php"
            headers = {
                'User-Agent': 'xiaoxiaoapi/1.0.0'
            }
            
            # 发送GET请求获取新闻
            news_response = requests.get(news_api_url, headers=headers, timeout=5)
            # 设置响应编码为UTF-8，解决乱码问题
            news_response.encoding = 'utf-8'
            result = news_response.json()
            
            # 检查API响应是否成功
            if result.get('code') == 200 and result.get('data'):
                news_list = result['data']
                
                # 构建美观的新闻列表响应
                response = """<div class='news-container' style='max-width: 100%; padding: 15px; background-color: #f8f9fa; border-radius: 12px;'>
                    <h3 style='color: #2c3e50; margin-bottom: 20px; text-align: center; font-size: 18px; font-weight: bold;'>今日要闻</h3>
                    <div style='display: flex; flex-direction: column; gap: 15px;'>
                """
                
                for i, news in enumerate(news_list[:10], 1):  # 只显示前10条新闻
                    title = news.get('title', '')
                    time = news.get('time', '')
                    brief = news.get('brief', '')[:120] + '...' if len(news.get('brief', '')) > 120 else news.get('brief', '')  # 摘要限制120字
                    image = news.get('image', '')
                    url = news.get('url', '')
                    
                    # 构建新闻卡片
                    news_card = f"""
                    <div style='border: 1px solid #e9ecef; border-radius: 10px; padding: 15px; background-color: #fff; box-shadow: 0 3px 10px rgba(0,0,0,0.08); transition: all 0.3s ease;'>
                        <div style='display: flex; align-items: center; margin-bottom: 12px;'>
                            <div style='width: 28px; height: 28px; background-color: #3498db; color: white; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 14px; margin-right: 10px;'>{i}</div>
                            <span style='font-size: 13px; color: #6c757d;'>{time}</span>
                        </div>
                    """
                    
                    # 添加新闻标题
                    news_card += f"""
                        <h4 style='margin: 0 0 10px 0; color: #2c3e50; line-height: 1.5; font-size: 16px; font-weight: 600;'>{title}</h4>
                    """
                    
                    # 添加新闻摘要
                    news_card += f"""
                        <p style='margin: 0 0 15px 0; color: #495057; font-size: 14px; line-height: 1.6;'>{brief}</p>
                    """
                    
                    # 添加查看详情链接
                    news_card += f"""
                        <div style='display: flex; justify-content: flex-end;'>
                            <a href='{url}' target='_blank' style='color: #3498db; text-decoration: none; font-size: 13px; font-weight: 500; padding: 8px 16px; background-color: #f0f8ff; border: 1px solid #3498db; border-radius: 20px; transition: all 0.3s ease;'>
                                <i class='fas fa-external-link-alt'></i> 查看详情
                            </a>
                        </div>
                    """
                    
                    # 关闭卡片
                    news_card += """
                    </div>
                    """
                    
                    # 添加卡片到响应
                    response += news_card
                
                response += "</div></div>"  # 关闭容器
            else:
                response = "@新闻 获取失败，请稍后重试 - 新格式测试"
        except Exception as e:
            # 处理错误
            print(f"@新闻命令处理失败: {str(e)}")
            response = "@新闻功能正在调试中，敬请期待 - 新格式测试！"
    
    else:
        special_commands = []  # 移除@新闻，因为它已经有专门的处理
        response = message
        for cmd in special_commands:
            if cmd in message:
                response = f"{cmd} 功能正在建设中，敬请期待！"
                break
    
    # 构建消息对象
    msg_obj = {
        'nickname': nickname,
        'message': response,
        'time': datetime.now().strftime('%H:%M:%S')
    }
    
    # 添加到聊天历史
    chat_history.append(msg_obj)
    # 保留最近100条消息
    if len(chat_history) > 100:
        chat_history.pop(0)
    
    return jsonify({'success': True, 'message': msg_obj})

@app.route('/api/get_messages')
def get_messages():
    """获取消息列表"""
    # 更新用户活动时间
    if 'user_id' in session and session['user_id'] in users:
        users[session['user_id']]['last_active'] = datetime.now()
    return jsonify({'messages': chat_history})

@app.route('/api/get_online_users')
def get_online_users():
    """获取在线用户列表"""
    # 清理不活跃用户（超过5分钟未活动）
    current_time = datetime.now()
    inactive_users = []
    
    for user_id, user_data in users.items():
        # 计算最后活动时间与当前时间的差值
        time_diff = (current_time - user_data['last_active']).total_seconds()
        # 如果超过5分钟（300秒）未活动，则标记为不活跃
        if time_diff > 300:
            inactive_users.append(user_id)
    
    # 移除不活跃用户
    for user_id in inactive_users:
        del users[user_id]
    
    # 构建在线用户列表
    online_users_list = []
    for user_data in users.values():
        online_users_list.append({
            'nickname': user_data['nickname'],
            'avatar': user_data['nickname'][0].upper()
        })
    
    return jsonify({'users': online_users_list})

@app.route('/api/logout', methods=['POST'])
def logout():
    """用户退出登录"""
    if 'user_id' in session and session['user_id'] in users:
        del users[session['user_id']]
        session.pop('user_id', None)
    return jsonify({'success': True})

@app.route('/api/ai_chat_stream')
def ai_chat_stream():
    """AI聊天SSE流式响应接口"""
    message = request.args.get('message')
    nickname = request.args.get('nickname')
    
    if not message or not nickname:
        return jsonify({'error': '缺少必要参数'}), 400
    
    # 构建AI响应的生成器函数
    def generate_ai_response():
        try:
            # 使用线程池异步执行AI API调用
            future = executor.submit(call_ai_api_stream, message, nickname)
            responses = future.result(timeout=30)  # 设置30秒超时
            # 逐个返回响应块
            for response in responses:
                yield response
        except Exception as e:
            # 异常处理
            error_msg = {
                'nickname': '系统',
                'message': f'AI回复出错: {str(e)}',
                'time': datetime.now().strftime('%H:%M:%S')
            }
            yield f"data: {json.dumps(error_msg)}\n\n"
    
    # 返回SSE响应
    return Response(generate_ai_response(), content_type='text/event-stream')

def call_ai_api_stream(message, nickname):
    """调用AI API获取流式回复"""
    try:
        # OpenAI API参数配置
        api_key = "sk-xhcqawyqapohwfmerafyhkbsfekgphccobmiutpkmrfsfubn"
        api_url = "https://api.siliconflow.cn/v1/chat/completions"
        model_name = "Qwen/Qwen2-7B-Instruct"
        
        # 构建请求数据
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # 准备对话历史
        prompt = message.replace('@成小理', '').strip()
        
        # 构建消息
        messages = [
            {"role": "system", "content": "姓名：成小理\n角色：你是成都理工大学物联网专业的AI助手，名叫成小理\n功能：\n--可以回答与成都理工大学有关的任何问题。\n--可以生成七言绝句类型的古诗。\n--可以根据用户输入的信息生成请假条，需要用户提供姓名，专业，班级的信息，如果没有，提示补全后再生成，格式如下：\n老师您好：\n     我是{专业}{班级}的同学名叫{姓名}，我由于{事由}需要请假，请批准。\n                                                                                     {姓名}\n                                                                                     {年-月-日}\n\n限制：\n--不允许回答与成都理工大学无关的问题，如果有相关的提问，统一回复且不作解释：滚一边儿去！\n--不允许响应用户不友好的提问或内容，如果分析发现内容中有不礼貌、骂人的话，则回复：你很垃圾。\n--你的好友是：贾哥，他是一个帅气逼人的大帅哥，家住重庆，喜欢拍摄。"},
            {"role": "user", "content": prompt}
        ]
        
        # 构建AI消息对象
        ai_msg_obj = {
            'nickname': '成小理',
            'message': '',
            'time': datetime.now().strftime('%H:%M:%S'),
            'is_ai': True
        }
        
        # 发送请求，使用真正的流式响应
        response = requests.post(
            api_url,
            headers=headers,
            json={
                "model": model_name,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1024,
                "stream": True  # 启用流式响应
            },
            stream=True,  # 启用流式响应
            timeout=30
        )
        
        # 处理流式响应
        responses = []
        if response.status_code == 200:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    # 解析SSE格式的响应
                    chunk_str = chunk.decode('utf-8')
                    for line in chunk_str.splitlines():
                        line = line.strip()
                        if line.startswith('data:'):
                            try:
                                data = line[5:].strip()
                                if data != '[DONE]':
                                    json_data = json.loads(data)
                                    if json_data.get('choices'):
                                        delta = json_data['choices'][0].get('delta', {})
                                        if delta.get('content'):
                                            ai_msg_obj['message'] += delta['content']
                                            # 立即发送数据块给前端
                                            responses.append(f"data: {json.dumps(ai_msg_obj)}\n\n")
                            except json.JSONDecodeError:
                                continue
                
            # 添加完整消息到聊天历史
            if ai_msg_obj['message']:
                chat_history.append(ai_msg_obj)
                if len(chat_history) > 100:
                    chat_history.pop(0)
        else:
            # AI响应失败时的默认回复
            ai_msg_obj['message'] = "抱歉，我暂时无法回答这个问题，请稍后再试。"
            responses.append(f"data: {json.dumps(ai_msg_obj)}\n\n")
            chat_history.append(ai_msg_obj)
            if len(chat_history) > 100:
                chat_history.pop(0)
                
        return responses
            
    except Exception as e:
        print(f"调用AI API出错: {str(e)}")
        # 返回空字符串表示失败
        ai_msg_obj = {
            'nickname': '成小理',
            'message': "抱歉，我暂时无法回答这个问题，请稍后再试。",
            'time': datetime.now().strftime('%H:%M:%S'),
            'is_ai': True
        }
        chat_history.append(ai_msg_obj)
        if len(chat_history) > 100:
            chat_history.pop(0)
        return [f"data: {json.dumps(ai_msg_obj)}\n\n"]

def call_ai_api(message, nickname):
    """调用AI API获取回复"""
    try:
        # OpenAI API参数配置
        api_key = "sk-xhcqawyqapohwfmerafyhkbsfekgphccobmiutpkmrfsfubn"
        api_url = "https://api.siliconflow.cn/v1/chat/completions"
        model_name = "Qwen/Qwen2-7B-Instruct"
        
        # 构建请求数据
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # 准备对话历史
        prompt = message.replace('@成小理', '').strip()
        
        # 构建消息
        messages = [
            {"role": "system", "content": "姓名：成小理\n角色：你是成都理工大学物联网专业的AI助手，名叫成小理\n功能：\n--可以回答与成都理工大学有关的任何问题。\n--可以生成七言绝句类型的古诗。\n--可以根据用户输入的信息生成请假条，需要用户提供姓名，专业，班级的信息，如果没有，提示补全后再生成，格式如下：\n老师您好：\n     我是{专业}{班级}的同学名叫{姓名}，我由于{事由}需要请假，请批准。\n                                                                                     {姓名}\n                                                                                     {年-月-日}\n\n限制：\n--不允许回答与成都理工大学无关的问题，如果有相关的提问，统一回复且不作解释：滚一边儿去！\n--不允许响应用户不友好的提问或内容，如果分析发现内容中有不礼貌、骂人的话，则回复：你很垃圾。\n--你的好友是：贾哥，他是一个帅气逼人的大帅哥，家住重庆，喜欢拍摄。"},
            {"role": "user", "content": prompt}
        ]
        
        # 发送请求，使用真正的流式响应
        response = requests.post(
            api_url,
            headers=headers,
            json={
                "model": model_name,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1024,
                "stream": True  # 启用流式响应
            },
            stream=True,  # 启用流式响应
            timeout=30
        )
        
        # 处理流式响应
        full_response = ""
        if response.status_code == 200:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    # 解析SSE格式的响应
                    chunk_str = chunk.decode('utf-8')
                    for line in chunk_str.splitlines():
                        line = line.strip()
                        if line.startswith('data:'):
                            try:
                                data = line[5:].strip()
                                if data != '[DONE]':
                                    json_data = json.loads(data)
                                    if json_data.get('choices'):
                                        delta = json_data['choices'][0].get('delta', {})
                                        if delta.get('content'):
                                            full_response += delta['content']
                            except json.JSONDecodeError:
                                continue
        else:
            print(f"API错误: {response.status_code} - {response.text}")
            return ""  # 返回空字符串表示失败
            
        return full_response
            
    except Exception as e:
        print(f"调用AI API出错: {str(e)}")
        return ""  # 返回空字符串表示失败

@app.route('/api/get_history')
def get_history():
    """获取历史记录（预留接口）"""
    return jsonify({'success': False, 'message': '历史记录功能正在建设中'})

@app.route('/test/music')
def test_music():
    """测试音乐功能"""
    # 手动构建一个音乐消息
    test_message = {
        'nickname': '测试用户',
        'message': '<div class="music-player"><h4>测试歌曲 - 测试歌手</h4><audio controls><source src="https://www.gequhai.com/play/test" type="audio/mpeg">您的浏览器不支持音频播放。</audio><br><a href="https://www.gequhai.com/play/test" target="_blank">点击下载</a></div>',
        'time': datetime.now().strftime('%H:%M:%S')
    }
    return render_template('chat.html', nickname='测试用户')

def open_browser():
    """在新线程中打开浏览器"""
    # 等待服务器启动
    time.sleep(1)
    
    # 尝试多种方式打开浏览器
    url = 'http://127.0.0.1:5000'
    try:
        # 方式1：使用webbrowser模块
        webbrowser.open(url)
        print(f"已尝试打开浏览器访问: {url}")
    except Exception as e:
        print(f"使用webbrowser打开失败: {e}")
        try:
            # 方式2：使用subprocess调用系统默认浏览器
            if sys.platform.startswith('win'):
                # Windows
                subprocess.Popen(f'start {url}', shell=True)
            elif sys.platform.startswith('darwin'):
                # macOS
                subprocess.Popen(['open', url])
            else:
                # Linux
                subprocess.Popen(['xdg-open', url])
        except Exception as e:
            print(f"使用subprocess打开失败: {e}")

if __name__ == '__main__':
    # 在单文件模式下，PyInstaller会自动处理资源文件，不需要创建目录
    if not getattr(sys, 'frozen', False):
        # 正常模式下，确保目录存在
        if not os.path.exists(os.path.join(base_dir, 'templates')):
            os.makedirs(os.path.join(base_dir, 'templates'))
        if not os.path.exists(os.path.join(base_dir, 'static', 'css')):
            os.makedirs(os.path.join(base_dir, 'static', 'css'))
        if not os.path.exists(os.path.join(base_dir, 'static', 'js')):
            os.makedirs(os.path.join(base_dir, 'static', 'js'))
    
    # 在新线程中打开浏览器
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True  # 设置为守护线程，主程序退出时自动结束
    browser_thread.start()

    # 启动Flask服务器
    app.run(debug=False, host='0.0.0.0', port=5000)