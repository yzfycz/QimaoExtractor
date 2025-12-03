#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本检查模块
"""

import threading
import requests
import wx
from .config import APP_NAME, APP_VERSION
from .logger_config import get_logger

class VersionChecker:
    """版本检查器"""

    def __init__(self):
        self.logger = get_logger("version_checker")
        self.check_url = "https://api.github.com/repos/{repo}/releases/latest"
        self.repo_name = "your-username/qimao-extractor"  # 需要替换为实际的仓库

    def check_for_updates(self, parent_window=None, show_no_update_msg=False):
        """检查更新"""
        def check_thread():
            try:
                self.logger.info("开始检查版本更新...")

                # 这里使用模拟检查，实际项目中替换为真实的API调用
                # response = requests.get(self.check_url.replace("{repo}", self.repo_name), timeout=10)

                # 模拟版本检查结果
                import time
                time.sleep(2)  # 模拟网络延迟

                # 模拟没有更新
                latest_version = APP_VERSION
                download_url = ""
                release_notes = ""

                # 在实际项目中，这里会解析GitHub API响应
                # release_info = response.json()
                # latest_version = release_info['tag_name'].lstrip('v')
                # download_url = release_info['assets'][0]['browser_download_url'] if release_info['assets'] else ""
                # release_notes = release_info['body']

                wx.CallAfter(self._show_update_result, parent_window, latest_version, download_url, release_notes, show_no_update_msg)

            except Exception as e:
                self.logger.error(f"版本检查失败: {e}")
                if show_no_update_msg:
                    wx.CallAfter(self._show_check_error, parent_window)

        # 在后台线程中检查
        thread = threading.Thread(target=check_thread, daemon=True)
        thread.start()

    def _show_update_result(self, parent_window, latest_version, download_url, release_notes, show_no_update_msg):
        """显示更新结果"""
        try:
            if self._is_newer_version(latest_version, APP_VERSION):
                # 发现新版本
                message = f"""
发现新版本！

当前版本: {APP_VERSION}
最新版本: {latest_version}

是否立即下载最新版本？

更新内容:
{release_notes or '暂无更新说明'}
"""
                dlg = wx.MessageDialog(
                    parent_window,
                    message.strip(),
                    f"{APP_NAME} - 版本更新",
                    wx.YES_NO | wx.ICON_INFORMATION
                )

                if dlg.ShowModal() == wx.ID_YES and download_url:
                    # 打开下载链接
                    import webbrowser
                    webbrowser.open(download_url)

                dlg.Destroy()

            elif show_no_update_msg:
                # 没有更新
                dlg = wx.MessageDialog(
                    parent_window,
                    f"您使用的是最新版本 {APP_VERSION}",
                    f"{APP_NAME} - 版本检查",
                    wx.OK | wx.ICON_INFORMATION
                )
                dlg.ShowModal()
                dlg.Destroy()

        except Exception as e:
            self.logger.error(f"显示更新结果失败: {e}")
            if show_no_update_msg:
                self._show_check_error(parent_window)

    def _show_check_error(self, parent_window):
        """显示检查错误"""
        try:
            dlg = wx.MessageDialog(
                parent_window,
                "无法检查版本更新，请稍后重试或访问项目主页查看。",
                f"{APP_NAME} - 版本检查失败",
                wx.OK | wx.ICON_WARNING
            )
            dlg.ShowModal()
            dlg.Destroy()
        except Exception as e:
            self.logger.error(f"显示错误对话框失败: {e}")

    def _is_newer_version(self, latest, current):
        """比较版本号"""
        try:
            def version_to_tuple(v):
                return tuple(map(int, v.split('.')))

            return version_to_tuple(latest) > version_to_tuple(current)
        except:
            return False

    def get_version_info(self):
        """获取版本信息"""
        return {
            "app_name": APP_NAME,
            "version": APP_VERSION,
            "build_date": "2024-12-03",
            "author": "迎着风雨成长",
            "description": "专为视障用户设计的链接提取工具",
            "copyright": "Copyright (c) 2024 迎着风雨成长",
            "license": "MIT License",
            "website": "https://github.com/your-username/qimao-extractor",  # 需要替换为实际URL
        }