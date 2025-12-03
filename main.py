#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
七猫中文网书籍链接提取器 - 无障碍版本
主程序入口
专为视障用户设计，完全支持键盘操作和屏幕阅读器
"""

import wx
import sys
import os
from src.accessible_gui import MainFrame
from src.config import APP_NAME, APP_VERSION
from src.logger_config import get_logger, log_exception


class QimaoApp(wx.App):
    """主应用程序类"""

    def OnInit(self):
        """应用程序初始化"""
        # 设置应用程序名称
        self.SetAppName(APP_NAME)

        # 创建主窗口
        self.frame = MainFrame()
        self.frame.Show()
        self.frame.Center()

        # 设置焦点到第一个控件
        wx.CallAfter(self.frame.set_initial_focus)

        return True

    def OnExit(self):
        """应用程序退出"""
        return 0


def main():
    """主函数"""
    logger = get_logger("main")

    try:
        logger.info("启动七猫中文网链接提取器")
        logger.info(f"版本: {APP_VERSION}")

        # 创建应用程序
        app = QimaoApp(redirect=False)
        logger.info("wx应用程序创建成功")

        # 运行应用程序
        logger.info("进入主事件循环")
        app.MainLoop()

    except Exception as e:
        # 错误处理
        error_msg = f"程序启动失败: {str(e)}"
        logger.error(error_msg)
        log_exception(e, "程序启动期间发生异常")

        # 尝试显示错误对话框
        try:
            app = wx.App()
            dlg = wx.MessageDialog(
                None,
                error_msg,
                "程序错误",
                wx.OK | wx.ICON_ERROR
            )
            dlg.ShowModal()
            dlg.Destroy()
        except Exception as dialog_error:
            logger.error(f"显示错误对话框失败: {dialog_error}")

        sys.exit(1)


if __name__ == "__main__":
    main()