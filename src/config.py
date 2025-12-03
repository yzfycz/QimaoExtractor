# -*- coding: utf-8 -*-
"""
配置文件
"""

# 应用程序信息
APP_NAME = "七猫中文网书籍链接提取器"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "专为视障用户设计的书籍链接提取工具"

# 默认设置
DEFAULT_SETTINGS = {
    "default_url": "https://www.qimao.com/shuku/a-206-a-a-a-a-1-click-1/",
    "request_delay": 1.0,  # 请求延迟（秒）
    "timeout": 10,  # 请求超时（秒）
    "max_retries": 3,  # 最大重试次数
    "output_dir": "output",  # 输出目录
    "enable_sound": True,  # 启用声音提示
    "enable_announcements": True,  # 启用语音播报
}

# 键盘快捷键
HOTKEYS = {
    "detect_max_pages": "Ctrl+D",
    "start_extraction": "Ctrl+S",
    "stop_extraction": "Ctrl+T",
    "save_results": "Ctrl+R",
    "clear_results": "Ctrl+L",
    "exit_app": "Alt+F4",
    "help": "F1",
    "about": "F2",
    "focus_url": "Alt+U",
    "focus_start_page": "Alt+S",
    "focus_end_page": "Alt+E",
    "focus_results": "Alt+R",
}

# 控件标签（用于无障碍访问）
ACCESSIBILITY_LABELS = {
    "url_input": "基础URL输入框，请输入七猫中文网分类页面URL",
    "start_page_input": "起始页码输入框",
    "end_page_input": "结束页码输入框",
    "max_pages_label": "检测到的最大页数",
    "detect_button": "检测最大页数按钮，Ctrl+D",
    "start_button": "开始提取按钮，Ctrl+S",
    "stop_button": "停止提取按钮，Ctrl+T",
    "save_button": "保存结果按钮，Ctrl+R",
    "clear_button": "清空结果按钮，Ctrl+L",
    "progress_bar": "进度条",
    "status_label": "状态标签",
    "results_text": "结果显示区域，Alt+R",
}

# 状态提示消息（用于状态栏显示）
STATUS_MESSAGES = {
    "app_started": "程序已启动，欢迎使用七猫中文网书籍链接提取器",
    "detecting_max_pages": "正在检测最大页数，请稍候",
    "max_pages_detected": "检测完成，最大页数为{count}页",
    "extraction_started": "开始提取链接，从第{start}页到第{end}页",
    "extraction_stopped": "提取已停止",
    "extraction_completed": "提取完成，共提取{count}个链接",
    "results_saved": "结果已保存到文件：{filename}",
    "results_cleared": "结果已清空",
    "error": "发生错误：{message}",
    "invalid_url": "URL格式不正确，请检查输入",
    "invalid_page_range": "页码范围不正确，起始页不能大于结束页",
    "ready": "就绪",
}

# 声音文件路径（如果需要）
SOUND_FILES = {
    "success": "sounds/success.wav",
    "error": "sounds/error.wav",
    "complete": "sounds/complete.wav",
    "notification": "sounds/notification.wav",
}