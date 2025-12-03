# -*- coding: utf-8 -*-
"""
无障碍GUI界面模块
"""

import wx
import wx.xrc
import threading
import os
from .accessibility import AccessibilityHelper, KeyboardNavigator
from .extractor import LinkExtractor
from .config import (
    APP_NAME, APP_VERSION, DEFAULT_SETTINGS, HOTKEYS,
    ACCESSIBILITY_LABELS, STATUS_MESSAGES
)
from .logger_config import get_logger, log_exception, log_file_operation, set_log_level


class MainFrame(wx.Frame):
    """主窗口类"""

    def __init__(self):
        super().__init__(None, title=f"{APP_NAME} v{APP_VERSION}", size=(900, 700))

        # 初始化日志记录器
        self.logger = get_logger("gui")
        self.logger.info("初始化主窗口")

        # 初始化变量
        self.extractor = None
        self.accessibility = AccessibilityHelper(self)
        self.keyboard_navigator = KeyboardNavigator(self)
        self.log_text = None
        self.log_level_choice = None

        # 初始化控件ID
        self.init_ids()

        # 创建界面
        self.init_ui()
        self.init_accelerators()
        self.init_extractor()

        # 绑定事件
        self.bind_events()

        # 设置窗口属性
        self.SetMinSize((800, 600))
        self.Centre()

        self.logger.info("主窗口初始化完成")

    def init_ids(self):
        """初始化控件ID"""
        self.ID_DETECT = wx.NewId()
        self.ID_START = wx.NewId()
        self.ID_STOP = wx.NewId()
        self.ID_SAVE = wx.NewId()
        self.ID_CLEAR = wx.NewId()
        self.ID_HELP = wx.NewId()
        self.ID_ABOUT = wx.NewId()
        self.ID_FOCUS_URL = wx.NewId()
        self.ID_FOCUS_START = wx.NewId()
        self.ID_FOCUS_END = wx.NewId()
        self.ID_FOCUS_RESULT = wx.NewId()
        self.ID_LOG_LEVEL = wx.NewId()

    def init_ui(self):
        """初始化用户界面"""
        # 主面板
        main_panel = wx.Panel(self)
        main_panel.SetName("主面板")

        # 使用垂直BoxSizer进行布局
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # URL输入区域
        url_sizer = wx.BoxSizer(wx.HORIZONTAL)
        url_label = wx.StaticText(main_panel, label="基础URL(&U):", size=(80, -1))
        url_label.SetName("URL标签")
        self.url_ctrl = wx.TextCtrl(main_panel, value=DEFAULT_SETTINGS["default_url"])
        self.url_ctrl.SetName(ACCESSIBILITY_LABELS["url_input"])
        self.url_ctrl.SetToolTip("输入七猫中文网分类页面URL (Alt+U)")

        url_sizer.Add(url_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        url_sizer.Add(self.url_ctrl, 1, wx.EXPAND)
        main_sizer.Add(url_sizer, 0, wx.EXPAND | wx.ALL, 10)

        # 页码设置区域
        page_sizer = wx.BoxSizer(wx.HORIZONTAL)
        page_label = wx.StaticText(main_panel, label="页码设置:", size=(80, -1))
        page_label.SetName("页码设置标签")

        start_label = wx.StaticText(main_panel, label="起始页(&S):")
        start_label.SetName("起始页标签")
        self.start_page_ctrl = wx.SpinCtrl(main_panel, value="1", min=1, max=1000, size=(80, -1))
        self.start_page_ctrl.SetName(ACCESSIBILITY_LABELS["start_page_input"])
        self.start_page_ctrl.SetToolTip("设置起始页码 (Alt+S)")

        end_label = wx.StaticText(main_panel, label="结束页(&E):")
        end_label.SetName("结束页标签")
        self.end_page_ctrl = wx.SpinCtrl(main_panel, value="1", min=1, max=1000, size=(80, -1))
        self.end_page_ctrl.SetName(ACCESSIBILITY_LABELS["end_page_input"])
        self.end_page_ctrl.SetToolTip("设置结束页码 (Alt+E)")

        max_label = wx.StaticText(main_panel, label="最大页数:")
        max_label.SetName("最大页数标签")
        self.max_pages_label = wx.StaticText(main_panel, label="1")
        self.max_pages_label.SetName(ACCESSIBILITY_LABELS["max_pages_label"])

        page_sizer.Add(page_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        page_sizer.Add(start_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        page_sizer.Add(self.start_page_ctrl, 0, wx.RIGHT, 20)
        page_sizer.Add(end_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        page_sizer.Add(self.end_page_ctrl, 0, wx.RIGHT, 20)
        page_sizer.Add(max_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        page_sizer.Add(self.max_pages_label, 1, wx.EXPAND)
        main_sizer.Add(page_sizer, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        # 按钮区域
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)

        self.detect_btn = wx.Button(main_panel, label="检测最大页数 (Ctrl+D)", name=ACCESSIBILITY_LABELS["detect_button"])
        self.detect_btn.SetToolTip("检测分类的最大页数 (Ctrl+D)")
        button_sizer.Add(self.detect_btn, 0, wx.RIGHT, 10)

        self.start_btn = wx.Button(main_panel, label="开始提取 (Ctrl+S)", name=ACCESSIBILITY_LABELS["start_button"])
        self.start_btn.SetToolTip("开始提取链接 (Ctrl+S)")
        button_sizer.Add(self.start_btn, 0, wx.RIGHT, 10)

        self.stop_btn = wx.Button(main_panel, label="停止提取 (Ctrl+T)", name=ACCESSIBILITY_LABELS["stop_button"])
        self.stop_btn.SetToolTip("停止提取 (Ctrl+T)")
        self.stop_btn.Enable(False)
        button_sizer.Add(self.stop_btn, 0, wx.RIGHT, 10)

        self.save_btn = wx.Button(main_panel, label="保存结果 (Ctrl+R)", name=ACCESSIBILITY_LABELS["save_button"])
        self.save_btn.SetToolTip("保存提取结果到文件 (Ctrl+R)")
        self.save_btn.Enable(False)
        button_sizer.Add(self.save_btn, 0, wx.RIGHT, 10)

        self.clear_btn = wx.Button(main_panel, label="清空结果 (Ctrl+L)", name=ACCESSIBILITY_LABELS["clear_button"])
        self.clear_btn.SetToolTip("清空提取结果 (Ctrl+L)")
        button_sizer.Add(self.clear_btn)

        main_sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        # 进度条
        progress_sizer = wx.BoxSizer(wx.HORIZONTAL)
        progress_label = wx.StaticText(main_panel, label="进度:", size=(80, -1))
        progress_label.SetName("进度标签")
        self.progress_ctrl = wx.Gauge(main_panel, range=100, name=ACCESSIBILITY_LABELS["progress_bar"])
        self.progress_ctrl.SetToolTip("显示提取进度")

        progress_sizer.Add(progress_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        progress_sizer.Add(self.progress_ctrl, 1, wx.EXPAND)
        main_sizer.Add(progress_sizer, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        # 状态栏
        self.status_label = wx.StaticText(main_panel, label="就绪", name=ACCESSIBILITY_LABELS["status_label"])
        self.status_label.SetToolTip("显示当前操作状态")
        main_sizer.Add(self.status_label, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        # 日志级别选择区域
        log_sizer = wx.BoxSizer(wx.HORIZONTAL)
        log_label = wx.StaticText(main_panel, label="日志级别(&L):", name="日志级别标签")
        log_label.SetToolTip("选择日志显示级别 (Alt+L)")

        self.log_level_choice = wx.Choice(main_panel, choices=["🤫 安静模式 (WARNING)", "ℹ️ 标准模式 (INFO)", "🐛 调试模式 (DEBUG)"], name="日志级别选择器")
        self.log_level_choice.SetSelection(0)  # 默认安静模式
        self.log_level_choice.SetToolTip("选择日志显示级别")
        self.log_level_choice.SetMinSize((200, -1))

        log_sizer.Add(log_label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        log_sizer.Add(self.log_level_choice, 1, wx.EXPAND)
        main_sizer.Add(log_sizer, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        # 结果显示区域
        result_label = wx.StaticText(main_panel, label="提取结果(&R):", name="结果标签")
        result_label.SetToolTip("显示提取的书籍链接列表 (Alt+R)")
        main_sizer.Add(result_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.result_ctrl = wx.TextCtrl(
            main_panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.HSCROLL,
            size=(-1, 300),
            name=ACCESSIBILITY_LABELS["results_text"]
        )
        self.result_ctrl.SetToolTip("显示提取的书籍链接列表 (Alt+R)")
        main_sizer.Add(self.result_ctrl, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        main_panel.SetSizer(main_sizer)
        self.SetInitialSize()

    def init_accelerators(self):
        """初始化加速器"""
        entries = [
            (wx.ACCEL_CTRL, ord('D'), self.ID_DETECT),
            (wx.ACCEL_CTRL, ord('S'), self.ID_START),
            (wx.ACCEL_CTRL, ord('T'), self.ID_STOP),
            (wx.ACCEL_CTRL, ord('R'), self.ID_SAVE),
            (wx.ACCEL_CTRL, ord('L'), self.ID_CLEAR),
            (wx.ACCEL_NORMAL, wx.WXK_F1, self.ID_HELP),
            (wx.ACCEL_NORMAL, wx.WXK_F2, self.ID_ABOUT),
            (wx.ACCEL_ALT, ord('U'), self.ID_FOCUS_URL),
            (wx.ACCEL_ALT, ord('S'), self.ID_FOCUS_START),
            (wx.ACCEL_ALT, ord('E'), self.ID_FOCUS_END),
            (wx.ACCEL_ALT, ord('L'), self.ID_LOG_LEVEL),
            (wx.ACCEL_ALT, ord('R'), self.ID_FOCUS_RESULT),
        ]

        accel_table = wx.AcceleratorTable(entries)
        self.SetAcceleratorTable(accel_table)

    def init_extractor(self):
        """初始化提取器"""
        self.extractor = LinkExtractor(
            on_progress=self.on_progress,
            on_status=self.on_status,
            on_complete=self.on_complete,
            on_error=self.on_error
        )

    def bind_events(self):
        """绑定事件处理"""

        # 按钮事件
        self.detect_btn.Bind(wx.EVT_BUTTON, self.on_detect_max_pages)
        self.start_btn.Bind(wx.EVT_BUTTON, self.on_start_extraction)
        self.stop_btn.Bind(wx.EVT_BUTTON, self.on_stop_extraction)
        self.save_btn.Bind(wx.EVT_BUTTON, self.on_save_results)
        self.clear_btn.Bind(wx.EVT_BUTTON, self.on_clear_results)

        # 日志级别事件
        self.log_level_choice.Bind(wx.EVT_CHOICE, self.on_log_level_changed)

        # 菜单事件
        self.Bind(wx.EVT_MENU, self.on_detect_max_pages, id=self.ID_DETECT)
        self.Bind(wx.EVT_MENU, self.on_start_extraction, id=self.ID_START)
        self.Bind(wx.EVT_MENU, self.on_stop_extraction, id=self.ID_STOP)
        self.Bind(wx.EVT_MENU, self.on_save_results, id=self.ID_SAVE)
        self.Bind(wx.EVT_MENU, self.on_clear_results, id=self.ID_CLEAR)
        self.Bind(wx.EVT_MENU, self.on_help, id=self.ID_HELP)
        self.Bind(wx.EVT_MENU, self.on_about, id=self.ID_ABOUT)
        self.Bind(wx.EVT_MENU, lambda e: self.url_ctrl.SetFocus(), id=self.ID_FOCUS_URL)
        self.Bind(wx.EVT_MENU, lambda e: self.start_page_ctrl.SetFocus(), id=self.ID_FOCUS_START)
        self.Bind(wx.EVT_MENU, lambda e: self.end_page_ctrl.SetFocus(), id=self.ID_FOCUS_END)
        self.Bind(wx.EVT_MENU, lambda e: self.log_level_choice.SetFocus(), id=self.ID_LOG_LEVEL)
        self.Bind(wx.EVT_MENU, lambda e: self.result_ctrl.SetFocus(), id=self.ID_FOCUS_RESULT)

        # 窗口事件
        self.Bind(wx.EVT_CLOSE, self.on_close)

        # 键盘事件
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)

    def on_char_hook(self, event):
        """全局键盘事件处理"""
        keycode = event.GetKeyCode()
        modifiers = event.GetModifiers()

        # ESC键停止提取
        if keycode == wx.WXK_ESCAPE and self.extractor.is_running:
            self.on_stop_extraction(event)
            return

        # 其他快捷键已经在accelerator table中处理
        event.Skip()

    def set_initial_focus(self):
        """设置初始焦点"""
        self.url_ctrl.SetFocus()
        self.status_label.SetLabel(STATUS_MESSAGES["ready"])

    def show_message(self, message, title="提示", style=wx.OK | wx.ICON_INFORMATION):
        """显示消息对话框"""
        wx.MessageBox(message, title, style)

    def on_detect_max_pages(self, event):
        """检测最大页数"""
        url = self.url_ctrl.GetValue().strip()
        if not self.extractor.validate_url(url):
            wx.MessageBox(STATUS_MESSAGES["invalid_url"], "错误", wx.OK | wx.ICON_ERROR)
            return

        def detect():
            max_pages = self.extractor.detect_max_pages(url)
            wx.CallAfter(self.max_pages_label.SetLabel, str(max_pages))
            wx.CallAfter(self.end_page_ctrl.SetValue, max_pages)
            # 弹框提示检测结果
            wx.CallAfter(self.show_message, f"检测完成，最大页数为{max_pages}页", "检测完成")

        threading.Thread(target=detect, daemon=True).start()

    def on_start_extraction(self, event):
        """开始提取"""
        url = self.url_ctrl.GetValue().strip()
        if not self.extractor.validate_url(url):
            wx.MessageBox(STATUS_MESSAGES["invalid_url"], "错误", wx.OK | wx.ICON_ERROR)
            return

        start_page = self.start_page_ctrl.GetValue()
        end_page = self.end_page_ctrl.GetValue()

        if start_page > end_page:
            wx.MessageBox(STATUS_MESSAGES["invalid_page_range"], "错误", wx.OK | wx.ICON_ERROR)
            return

        # 更新界面状态
        self.start_btn.Enable(False)
        self.stop_btn.Enable(True)
        self.save_btn.Enable(False)
        self.result_ctrl.Clear()

        # 开始提取
        self.extractor.start_extraction(url, start_page, end_page)
        self.status_label.SetLabel("正在提取链接...")

    def on_stop_extraction(self, event):
        """停止提取"""
        self.extractor.stop_extraction()
        self.status_label.SetLabel("提取已停止")
        # 弹框提示停止提取
        self.show_message("提取已停止", "停止提取")

    def on_save_results(self, event):
        """保存结果"""
        try:
            if not self.extractor.extracted_links:
                wx.MessageBox("没有可保存的结果，请先提取链接", "提示", wx.OK | wx.ICON_INFORMATION)
                return

            self.logger.info(f"准备保存 {len(self.extractor.extracted_links)} 个链接")

            # 显示保存对话框
            wildcard = "文本文件 (*.txt)|*.txt|所有文件 (*.*)|*.*"
            dialog = wx.FileDialog(
                self,
                message="保存结果",
                defaultDir="output",
                defaultFile="url",
                wildcard=wildcard,
                style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT
            )

            if dialog.ShowModal() == wx.ID_OK:
                path = dialog.GetPath()
                self.logger.info(f"用户选择保存路径: {path}")

                # 确保文件扩展名
                if not path.endswith('.txt'):
                    path += '.txt'

                # 确保目录存在
                save_dir = os.path.dirname(path)
                if not os.path.exists(save_dir):
                    self.logger.debug(f"创建保存目录: {save_dir}")
                    os.makedirs(save_dir)

                # 直接保存到用户选择的路径
                try:
                    with open(path, 'w', encoding='utf-8') as f:
                        for link in self.extractor.extracted_links:
                            f.write(link + '\n')

                    self.logger.info(f"文件已保存到: {path}")
                    log_file_operation("写入", path, True)
                    # 弹框提示保存成功
                    self.show_message(f"结果已保存到文件：{path}\n共保存 {len(self.extractor.extracted_links)} 个链接", "保存成功")

                except Exception as save_error:
                    self.logger.error(f"保存文件时出错: {save_error}")
                    log_exception(save_error, f"GUI保存文件失败: {path}")
                    raise save_error

            dialog.Destroy()

        except Exception as e:
            self.logger.error(f"保存功能出错: {e}")
            log_exception(e, "GUI保存功能异常")
            wx.MessageBox(f"保存失败：{str(e)}", "错误", wx.OK | wx.ICON_ERROR)

    def on_clear_results(self, event):
        """清空结果"""
        self.result_ctrl.Clear()
        self.extractor.extracted_links = []
        self.save_btn.Enable(False)
        self.status_label.SetLabel("就绪")
        # 弹框提示清空结果
        self.show_message("结果已清空", "清空完成")

    def on_help(self, event):
        """显示帮助"""
        self.keyboard_navigator.show_help_dialog()

    def on_about(self, event):
        """显示关于对话框"""
        self.keyboard_navigator.show_about_dialog()

    def on_close(self, event):
        """窗口关闭事件"""
        if self.extractor.is_running:
            dlg = wx.MessageDialog(
                self,
                "正在提取中，确定要退出吗？",
                "确认退出",
                wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION
            )
            if dlg.ShowModal() != wx.ID_YES:
                dlg.Destroy()
                return
            dlg.Destroy()

        self.extractor.stop_extraction()
        event.Skip()

    # 提取器回调函数
    def on_progress(self, progress, current, total):
        """进度回调"""
        wx.CallAfter(self.progress_ctrl.SetValue, int(progress))
        # 更新状态标签显示进度
        percentage = int((current / total) * 100) if total > 0 else 0
        progress_text = f"链接提取，进度：{current}/{total}，{percentage}%"
        wx.CallAfter(self.status_label.SetLabel, progress_text)

    def on_status(self, status):
        """状态回调"""
        wx.CallAfter(self.status_label.SetLabel, status)

    def on_complete(self, links, processed_pages, total_pages):
        """完成回调"""
        self.logger.info(f"提取完成回调: 收到 {len(links)} 个链接，处理了 {processed_pages}/{total_pages} 页")

        wx.CallAfter(self.progress_ctrl.SetValue, 100)
        wx.CallAfter(self.start_btn.Enable, True)
        wx.CallAfter(self.stop_btn.Enable, False)
        wx.CallAfter(self.save_btn.Enable, True)

        # 显示结果
        result_text = "\n".join(links)
        wx.CallAfter(self.result_ctrl.SetValue, result_text)

        # 确保提取器中的链接数据也更新了
        self.extractor.extracted_links = links

        # 弹框提示完成信息
        complete_text = STATUS_MESSAGES["extraction_completed"].format(count=len(links))
        wx.CallAfter(self.show_message, complete_text, "提取完成")

    def on_error(self, error_message):
        """错误回调"""
        wx.CallAfter(self.start_btn.Enable, True)
        wx.CallAfter(self.stop_btn.Enable, False)
        # 弹框提示错误信息
        wx.CallAfter(wx.MessageBox, error_message, "错误", wx.OK | wx.ICON_ERROR)

    def on_log_level_changed(self, event):
        """日志级别改变事件"""
        selection = self.log_level_choice.GetSelection()
        level_names = ["WARNING", "INFO", "DEBUG"]
        selected_level = level_names[selection]

        success = set_log_level(selected_level)
        if success:
            self.status_label.SetLabel(f"日志级别已更改为: {selected_level}")
            self.logger.info(f"用户将日志级别更改为: {selected_level}")
        else:
            self.status_label.SetLabel("日志级别更改失败")
            self.logger.error("日志级别更改失败")