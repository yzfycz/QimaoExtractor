# -*- coding: utf-8 -*-
"""
无障碍功能模块
提供屏幕阅读器支持和语音播报功能
"""

import wx
import platform
import subprocess
import threading
import time
from .config import STATUS_MESSAGES, ACCESSIBILITY_LABELS


class AccessibilityHelper:
    """无障碍功能助手"""

    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.system = platform.system()
        self.voice_enabled = False  # 禁用语音播报

    def announce(self, message, force=False):
        """语音播报消息（已禁用）"""
        # 禁用语音播报功能，只保留控制台输出
        pass

    def _speak_message(self, message):
        """执行语音播报（已禁用）"""
        # 禁用语音播报功能
        pass

    def _speak_windows(self, message):
        """Windows语音播报（已禁用）"""
        # 禁用语音播报功能
        pass

    def _speak_macos(self, message):
        """macOS语音播报（已禁用）"""
        # 禁用语音播报功能
        pass

    def _speak_linux(self, message):
        """Linux语音播报（已禁用）"""
        # 禁用语音播报功能
        pass

    def set_control_accessibility(self, control, label=None, description=None):
        """设置控件的无障碍属性"""
        if label is None:
            label = ACCESSIBILITY_LABELS.get(control.GetName(), "")

        # 设置可访问性名称
        control.SetName(label)

        # 如果有描述，设置帮助文本
        if description:
            if hasattr(control, 'SetHelpText'):
                control.SetHelpText(description)

        # 确保控件可以获得焦点
        if hasattr(control, 'SetCanFocus'):
            control.SetCanFocus(True)

    def announce_state_change(self, control, new_state=None):
        """播报状态变化"""
        name = control.GetName()
        if new_state:
            message = f"{name}，{new_state}"
        else:
            message = f"{name}，状态已更新"
        self.announce(message)

    def announce_progress(self, current, total, description=""):
        """进度显示（禁用语音播报）"""
        # 禁用语音播报，保留进度逻辑（通过状态标签显示）
        percentage = int((current / total) * 100) if total > 0 else 0
        if description:
            status_text = f"{description}，进度：{current}/{total}，{percentage}%"
        else:
            status_text = f"进度：{current}/{total}，{percentage}%"

        # 更新状态标签而不是语音播报
        try:
            if hasattr(self.parent_frame, 'status_label'):
                wx.CallAfter(self.parent_frame.status_label.SetLabel, status_text)
        except:
            pass

    def play_sound(self, sound_type):
        """播放提示音（已禁用）"""
        # 禁用声音提示
        pass

    def announce_error(self, error_message):
        """错误提示（弹框显示）"""
        # 显示错误对话框
        try:
            wx.CallAfter(wx.MessageBox, error_message, "错误", wx.OK | wx.ICON_ERROR)
        except:
            pass

    def announce_success(self, success_message):
        """成功提示（弹框显示）"""
        # 显示成功对话框
        try:
            wx.CallAfter(wx.MessageBox, success_message, "成功", wx.OK | wx.ICON_INFORMATION)
        except:
            pass

    def announce_completion(self, completion_message):
        """完成提示（弹框显示）"""
        # 显示完成对话框
        try:
            wx.CallAfter(wx.MessageBox, completion_message, "完成", wx.OK | wx.ICON_INFORMATION)
        except:
            pass


class KeyboardNavigator:
    """键盘导航助手"""

    def __init__(self, parent_frame):
        self.parent_frame = parent_frame
        self.accessibility = AccessibilityHelper(parent_frame)
        from .version_checker import VersionChecker
        self.version_checker = VersionChecker()
        self.setup_global_hotkeys()

    def setup_global_hotkeys(self):
        """设置全局热键"""
        from .config import HOTKEYS

        # 注册热键
        hotkey_map = {
            HOTKEYS["help"]: self.on_help,
            HOTKEYS["about"]: self.on_about,
            HOTKEYS["exit_app"]: self.on_exit,
        }

        for hotkey, handler in hotkey_map.items():
            if hotkey:
                accel_tbl = self.parse_accelerator(hotkey)
                if accel_tbl:
                    self.parent_frame.Bind(wx.EVT_MENU, handler, accel_tbl)

    def parse_accelerator(self, accel_str):
        """解析加速器字符串"""
        # 这里需要实现加速器解析
        # 由于wxPython的热键设置比较复杂，暂时返回None
        return None

    def on_help(self, event):
        """帮助热键处理"""
        self.accessibility.announce("打开帮助对话框")
        self.show_help_dialog()

    def on_about(self, event):
        """关于热键处理"""
        self.accessibility.announce("打开关于对话框")
        self.show_about_dialog()

    def on_exit(self, event):
        """退出热键处理"""
        self.accessibility.announce("正在退出程序")
        self.parent_frame.Close()

    def show_help_dialog(self):
        """显示帮助对话框"""
        help_text = """
七猫中文网书籍链接提取器 - 使用帮助

快捷键：
Ctrl+D - 检测最大页数
Ctrl+S - 开始提取
Ctrl+T - 停止提取
Ctrl+R - 保存结果
Ctrl+L - 清空结果
F1 - 显示帮助
F2 - 关于程序
Alt+F4 - 退出程序

导航快捷键：
Alt+U - 跳转到URL输入框
Alt+S - 跳转到起始页码
Alt+E - 跳转到结束页码
Alt+R - 跳转到结果显示区域

Tab - 在控件间切换
Shift+Tab - 反向切换
Enter - 确认操作
Space - 激活按钮
箭头键 - 在列表中导航

使用说明：
1. 输入七猫中文网分类页面URL
2. 点击检测最大页数按钮获取页数
3. 设置要提取的页码范围
4. 点击开始提取按钮
5. 提取完成后可保存结果
        """

        dlg = wx.MessageDialog(
            self.parent_frame,
            help_text.strip(),
            "使用帮助",
            wx.OK | wx.ICON_INFORMATION
        )
        dlg.ShowModal()
        dlg.Destroy()

    def show_about_dialog(self):
        """显示关于对话框"""
        from .config import APP_NAME, APP_VERSION, APP_DESCRIPTION

        about_text = f"""
{APP_NAME} v{APP_VERSION}

{APP_DESCRIPTION}

✨ 核心功能：
- 自动检测分类页面的最大页数
- 批量提取指定页码范围的书籍链接
- 智能去重，避免重复链接
- 详细的日志系统，支持三种级别切换

🎯 无障碍特性：
- 完整的键盘操作支持（无需鼠标）
- 屏幕阅读器完美兼容（NVDA、JAWS等）
- 专业的快捷键设计
- 清晰的控件焦点管理
- 实时状态反馈

⌨️ 快捷键：
- Alt+U: 聚焦URL输入框
- Alt+S/E: 聚焦起始/结束页码
- Alt+L: 日志级别选择
- Alt+R: 聚焦结果区域
- Ctrl+D: 检测最大页数
- Ctrl+S: 开始提取
- Ctrl+T: 停止提取
- Ctrl+R: 保存结果
- Ctrl+L: 清空结果
- F1: 帮助信息
- F2: 关于对话框

🔧 日志级别：
- 安静模式：只显示警告和错误
- 标准模式：显示操作信息和错误
- 调试模式：显示所有详细信息

📝 版本信息：
- 作者：迎着风雨成长
- 许可：MIT License
- 构建日期：2024-12-03

开发：Python + wxPython
专为视障用户提供无障碍体验
        """

        # 创建自定义对话框，包含版本检查按钮
        dlg = wx.Dialog(self.parent_frame, title=f"关于 {APP_NAME}", size=(500, 400))

        # 添加文本控件
        text_ctrl = wx.TextCtrl(dlg, value=about_text.strip(), style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
        text_ctrl.SetMinSize((450, 300))

        # 添加按钮
        btn_sizer = dlg.CreateButtonSizer(wx.OK | wx.CANCEL)

        # 添加版本检查按钮
        check_update_btn = wx.Button(dlg, label="检查更新")
        help_btn = wx.Button(dlg, label="使用帮助")

        # 设置按钮标签
        dlg.FindWindowById(wx.ID_OK).SetLabel("确定")
        dlg.FindWindowById(wx.ID_CANCEL).SetLabel("关闭")

        # 布局
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        main_sizer.Add(text_ctrl, 1, wx.EXPAND | wx.ALL, 10)

        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        button_sizer.Add(check_update_btn, 0, wx.RIGHT, 5)
        button_sizer.Add(help_btn, 0, wx.RIGHT, 5)
        button_sizer.AddStretchSpacer(1)
        button_sizer.Add(btn_sizer, 0)

        main_sizer.Add(button_sizer, 0, wx.EXPAND | wx.ALL, 10)

        dlg.SetSizer(main_sizer)

        # 绑定事件
        check_update_btn.Bind(wx.EVT_BUTTON, lambda e: self.check_for_updates())
        help_btn.Bind(wx.EVT_BUTTON, lambda e: self.show_help_dialog())

        # 显示对话框
        dlg.Center()
        result = dlg.ShowModal()
        dlg.Destroy()

    def check_for_updates(self):
        """检查更新"""
        self.version_checker.check_for_updates(self.parent_frame, show_no_update_msg=True)