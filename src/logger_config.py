# -*- coding: utf-8 -*-
"""
日志配置模块
"""

import logging
import logging.handlers
import os
import sys
from datetime import datetime
import traceback
import threading


class ColoredFormatter(logging.Formatter):
    """彩色控制台日志格式化器"""

    # ANSI颜色代码
    COLORS = {
        'DEBUG': '\033[36m',    # 青色
        'INFO': '\033[32m',     # 绿色
        'WARNING': '\033[33m',  # 黄色
        'ERROR': '\033[31m',    # 红色
        'CRITICAL': '\033[35m', # 紫色
    }
    RESET = '\033[0m'

    def format(self, record):
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.RESET}"
        return super().format(record)


class DetailedFormatter(logging.Formatter):
    """详细的文件日志格式化器"""

    def format(self, record):
        # 添加详细信息
        if record.exc_info:
            record.exc_text = self.formatException(record.exc_info)

        # 添加线程信息
        record.thread_name = threading.current_thread().name
        record.thread_id = threading.get_ident()

        return super().format(record)


class LoggerManager:
    """日志管理器"""

    def __init__(self, app_name="qimao_extractor"):
        self.app_name = app_name
        self.loggers = {}
        self.console_handler = None
        self.file_handler = None
        self._setup_logging()

    def set_log_level(self, level):
        """动态设置日志级别（同时影响控制台和文件）"""
        success = False
        logger = self.get_logger("system")

        if self.console_handler:
            self.console_handler.setLevel(level)
            success = True

        if self.file_handler:
            self.file_handler.setLevel(level)
            success = True

        if success:
            logger.info(f"日志级别已更改为: {logging.getLevelName(level)}")

        return success

    def _setup_logging(self):
        """设置日志系统"""
        # 获取应用程序运行目录（兼容开发环境和打包环境）
        # 检查是否在 Nuitka 环境中运行
        nuitka_env = os.environ.get('NUITKA_ONEFILE_PARENT', None)

        if nuitka_env:
            # Nuitka onefile 环境，使用实际exe目录
            exe_path = os.path.abspath(sys.argv[0])
            app_dir = os.path.dirname(exe_path)
        elif getattr(sys, 'frozen', False):
            # 其他打包环境（如 PyInstaller）
            exe_path = os.path.abspath(sys.argv[0])
            app_dir = os.path.dirname(exe_path)
        else:
            # 开发环境
            app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 创建logs目录
        log_dir = os.path.join(app_dir, "logs")
        log_dir = os.path.abspath(log_dir)
        try:
            os.makedirs(log_dir, exist_ok=True)
        except Exception as e:
            # 如果无法在应用程序目录创建，则尝试临时目录
            import tempfile
            log_dir = os.path.join(tempfile.gettempdir(), f"{self.app_name}_logs")
            os.makedirs(log_dir, exist_ok=True)

        # 生成日志文件路径
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = os.path.join(log_dir, f"{self.app_name}_{today}.log")

        # 记录日志文件位置（用于用户）
        try:
            print(f"日志目录: {log_dir}")
            print(f"日志文件: {log_file}")
            # 尝试写入一条测试日志
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n=== 程序启动 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")
            print("[OK] 日志系统已初始化")
        except Exception as e:
            print(f"[WARNING] 日志初始化警告: {e}")
            print(f"  尝试位置: {log_file}")

        # 设置根日志级别
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)

        # 清除现有处理器
        root_logger.handlers.clear()

        # 1. 控制台处理器（彩色输出）
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.WARNING)  # 默认安静模式
        self.console_handler = console_handler
        console_formatter = ColoredFormatter(
            fmt='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)

        # 2. 文件处理器（受日志级别控制）
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.WARNING)  # 默认安静模式
        self.file_handler = file_handler
        file_formatter = DetailedFormatter(
            fmt='''%(asctime)s [%(levelname)s] %(name)s:%(lineno)d
线程: %(thread_name)s (%(thread_id)d)
消息: %(message)s
%(exc_text)s
---''',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)

        # 记录日志系统启动
        logger = self.get_logger("system")
        logger.info("="*50)
        logger.info(f"{self.app_name} 日志系统启动")
        logger.info(f"日志目录: {log_dir}")
        logger.info(f"日志文件: {log_file}")
        logger.info("日志级别控制: 同时影响控制台和文件输出")
        logger.info("="*50)

    def get_logger(self, name=None):
        """获取日志记录器"""
        if name is None:
            name = self.app_name

        if name not in self.loggers:
            self.loggers[name] = logging.getLogger(name)

        return self.loggers[name]

    def log_function_call(self, func_name, args=None, kwargs=None, level=logging.DEBUG):
        """记录函数调用"""
        logger = self.get_logger("function_trace")
        msg = f"调用函数: {func_name}"

        if args:
            msg += f"\n  位置参数: {args}"
        if kwargs:
            msg += f"\n  关键字参数: {kwargs}"

        logger.log(level, msg)

    def log_exception(self, exception, context=""):
        """记录异常详情"""
        logger = self.get_logger("exception")
        msg = f"异常发生: {type(exception).__name__}: {exception}"
        if context:
            msg = f"{context}\n{msg}"

        logger.error(msg, exc_info=True)

    def log_web_request(self, url, method="GET", status_code=None, response_time=None, error=None):
        """记录网络请求"""
        logger = self.get_logger("web_request")

        if error:
            logger.error(f"网络请求失败: {method} {url}\n错误: {error}")
        else:
            msg = f"网络请求: {method} {url}"
            if status_code:
                msg += f" -> {status_code}"
            if response_time:
                msg += f" ({response_time:.3f}s)"
            logger.info(msg)

    def log_extraction_progress(self, current, total, page_url, links_found):
        """记录提取进度"""
        logger = self.get_logger("extraction")
        logger.info(f"提取进度: {current}/{total} - {page_url} - 找到 {len(links_found)} 个链接")

    def log_file_operation(self, operation, file_path, success=True, error=None):
        """记录文件操作"""
        logger = self.get_logger("file_operation")

        if success:
            logger.info(f"文件操作成功: {operation} - {file_path}")
        else:
            logger.error(f"文件操作失败: {operation} - {file_path}\n错误: {error}")

    def cleanup_old_logs(self, days_to_keep=30):
        """清理旧日志文件"""
        logger = self.get_logger("maintenance")
        log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs")

        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (days_to_keep * 24 * 60 * 60)

            deleted_count = 0
            for filename in os.listdir(log_dir):
                file_path = os.path.join(log_dir, filename)
                if os.path.isfile(file_path) and filename.endswith('.log'):
                    if os.path.getmtime(file_path) < cutoff_time:
                        os.remove(file_path)
                        deleted_count += 1
                        logger.info(f"删除旧日志文件: {filename}")

            if deleted_count > 0:
                logger.info(f"清理完成，删除了 {deleted_count} 个旧日志文件")

        except Exception as e:
            logger.error(f"清理旧日志失败: {e}")


# 全局日志管理器实例
logger_manager = LoggerManager()

# 便捷函数
def get_logger(name=None):
    """获取日志记录器的便捷函数"""
    return logger_manager.get_logger(name)

def set_log_level(level_name):
    """设置日志级别的便捷函数"""
    import logging
    level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL
    }
    level = level_map.get(level_name.upper(), logging.WARNING)
    return logger_manager.set_log_level(level)

def log_exception(exception, context=""):
    """记录异常的便捷函数"""
    logger_manager.log_exception(exception, context)

def log_function_call(func_name, args=None, kwargs=None):
    """记录函数调用的便捷函数"""
    logger_manager.log_function_call(func_name, args, kwargs)

def log_web_request(url, method="GET", status_code=None, response_time=None, error=None):
    """记录网络请求的便捷函数"""
    logger_manager.log_web_request(url, method, status_code, response_time, error)

def log_extraction_progress(current, total, page_url, links_found):
    """记录提取进度的便捷函数"""
    logger_manager.log_extraction_progress(current, total, page_url, links_found)

def log_file_operation(operation, file_path, success=True, error=None):
    """记录文件操作的便捷函数"""
    logger_manager.log_file_operation(operation, file_path, success, error)