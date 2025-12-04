# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 创建Analysis对象
analysis = Analysis(
    ['app.py'],  # 主入口文件
    pathex=[],  # 搜索路径
    binaries=[],  # 二进制文件
    datas=[
        ('templates', 'templates'),  # 包含templates文件夹
        ('static', 'static'),        # 包含static文件夹
        ('config', 'config'),        # 包含config文件夹
    ],
    hiddenimports=[],  # 隐藏的导入
    hookspath=[],  # 钩子路径
    hooksconfig={},  # 钩子配置
    runtime_hooks=[],  # 运行时钩子
    excludes=[],  # 排除的模块
    win_no_prefer_redirects=False,  # Windows不优先重定向
    win_private_assemblies=False,  # Windows不使用私有程序集
    cipher=block_cipher,  # 加密密码
    noarchive=False,  # 不创建存档
)

# 创建PYZ对象
pyz = PYZ(analysis.pure, analysis.zipped_data, cipher=block_cipher)

# 创建EXE对象
executable = EXE(
    pyz,  # PYZ对象
    analysis.scripts,  # 脚本
    analysis.binaries,  # 二进制文件
    analysis.zipfiles,  # 压缩文件
    analysis.datas,  # 数据文件
    [],  # 额外的资源
    name='chat_app',  # 可执行文件名称
    debug=False,  # 调试模式
    bootloader_ignore_signals=False,  # 引导程序忽略信号
    strip=False,  # 不剥离调试信息
    upx=True,  # 使用UPX压缩
    upx_exclude=[],  # UPX排除的文件
    runtime_tmpdir=None,  # 运行时临时目录
    console=True,  # 显示控制台
    disable_windowed_traceback=False,  # 不禁用窗口回溯
    argv_emulation=False,  # 不模拟argv
    target_arch=None,  # 目标架构
    codesign_identity=None,  # 代码签名身份
    entitlements_file=None,  # 权限文件
    onefile=True,  # 单文件打包模式
)
