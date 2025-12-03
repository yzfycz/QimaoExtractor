#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
七猫中文网书籍链接提取器 - Nuitka 打包脚本
一键打包生成单个exe文件，适用于无Python环境的用户
"""

import os
import sys
import subprocess
import shutil
import tempfile
from pathlib import Path

# 项目配置
PROJECT_NAME = "七猫中文网书籍链接提取器"
DEVELOPER = "迎着风雨成长"
EMAIL = "yzfycz01@qq.com"
MAIN_SCRIPT = "main.py"
ICON_FILE = "app_icon.ico"
OUTPUT_DIR = "dist"
BUILD_DIR = "build_temp"
FINAL_EXE_NAME = "七猫中文网书籍链接提取器.exe"


def read_version_from_config():
    """从配置文件读取版本号"""
    try:
        with open("src/config.py", "r", encoding="utf-8") as f:
            content = f.read()
            for line in content.split('\n'):
                if line.strip().startswith('APP_VERSION'):
                    version = line.split('=')[1].strip().strip('"').strip("'")
                    return version
    except Exception:
        pass
    return "1.0.0"


def check_dependencies():
    """检查必要的依赖"""
    print("[INFO] 检查打包环境...")

    # 检查Python版本
    if sys.version_info < (3, 8):
        print("[ERROR] 错误: 需要Python 3.8或更高版本")
        return False

    # 检查必要模块
    try:
        import nuitka
        try:
            version = getattr(nuitka, '__version__', 'unknown')
        except:
            version = 'installed'
        print(f"[OK] Nuitka 已安装: {version}")
    except ImportError:
        print("[ERROR] Nuitka 未安装，正在安装...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "nuitka"])
        print("[OK] Nuitka 安装完成")

    # 检查主要依赖
    required_modules = ["wx", "requests"]
    for module in required_modules:
        try:
            __import__(module)
            print(f"[OK] {module} 已安装")
        except ImportError:
            print(f"[ERROR] {module} 未安装，请先安装项目依赖")
            return False

    return True


def create_icon():
    """创建应用程序图标"""
    print("[INFO] 创建应用程序图标...")

    if os.path.exists(ICON_FILE):
        print(f"[OK] 图标文件已存在: {ICON_FILE}")
        return ICON_FILE

    # 使用PIL创建一个简单的图标
    try:
        from PIL import Image, ImageDraw, ImageFont

        # 创建256x256的图像
        img = Image.new('RGBA', (256, 256), (70, 130, 180, 255))  # 钢蓝色背景
        draw = ImageDraw.Draw(img)

        # 绘制书本图标
        book_color = (255, 255, 255, 255)  # 白色书本

        # 书本封面
        draw.rectangle([50, 60, 140, 180], fill=book_color, outline=(0, 0, 0, 255), width=2)
        # 书本页边
        draw.rectangle([140, 60, 200, 180], fill=(245, 245, 245, 255), outline=(0, 0, 0, 255), width=2)
        # 书本装饰线
        for y in range(80, 170, 15):
            draw.line([155, y, 185, y], fill=(200, 200, 200, 255), width=1)

        # 添加文字
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()

        draw.text((128, 220), "QIMAO", fill=(255, 255, 255, 255), font=font, anchor="mm")

        # 保存为ICO文件
        img.save(ICON_FILE, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
        print(f"[OK] 图标创建完成: {ICON_FILE}")
        return ICON_FILE

    except ImportError:
        print("[WARNING] PIL/Pillow未安装，跳过图标创建")
        return None
    except Exception as e:
        print(f"[ERROR] 图标创建失败: {e}")
        return None


def create_version_info():
    """创建版本信息文件"""
    version = read_version_from_config()

    version_info = f"""# UTF-8
#
# 版本信息文件
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=({version.replace('.', ',')},0),
    prodvers=({version.replace('.', ',')},0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          '040904B0',
          [
            StringStruct('CompanyName', '{DEVELOPER}'),
            StringStruct('FileDescription', '{PROJECT_NAME}'),
            StringStruct('FileVersion', '{version}'),
            StringStruct('InternalName', 'QimaoExtractor'),
            StringStruct('LegalCopyright', '© 2025 {DEVELOPER}'),
            StringStruct('OriginalFilename', '{FINAL_EXE_NAME}'),
            StringStruct('ProductName', '{PROJECT_NAME}'),
            StringStruct('ProductVersion', '{version}'),
            StringStruct('Comments', '专为视障用户设计的无障碍链接提取工具'),
            StringStruct('LegalTrademarks', 'All rights reserved'),
            StringStruct('PrivateBuild', 'Nuitka Build'),
            StringStruct('SpecialBuild', 'Production Build')
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""

    version_file = "version_info.txt"
    with open(version_file, "w", encoding="utf-8") as f:
        f.write(version_info)

    print(f"[OK] 版本信息文件创建完成: {version_file}")
    return version_file


def build_executable():
    """使用Nuitka打包应用程序"""
    print("[INFO] 开始打包应用程序...")

    version = read_version_from_config()
    version_file = create_version_info()
    icon_path = create_icon()

    # Nuitka命令参数
    nuitka_args = [
        sys.executable, "-m", "nuitka",

        # 基本参数
        "--standalone",
        "--onefile",
        "--assume-yes-for-downloads",
        "--remove-output",

        # 性能优化
        "--follow-imports",
        "--include-module=wx",
        "--include-module=wx._xml",
        "--include-module=wx._core",
        "--include-module=wx._aui",
        "--include-module=requests",
        "--include-module=threading",
        "--include-package=src",

        # 输出配置
        f"--output-dir={OUTPUT_DIR}",
        f"--output-filename={FINAL_EXE_NAME}",
        f"--windows-product-name={PROJECT_NAME}",
        f"--windows-company-name={DEVELOPER}",
        f"--windows-file-version={version}",
        f"--windows-product-version={version}",

        # 中文支持
        "--include-data-dir=src=src",

        # 隐藏控制台窗口
        "--windows-console-mode=disable",
    ]

    # 添加图标
    if icon_path and os.path.exists(icon_path):
        nuitka_args.extend([f"--windows-icon-from-ico={icon_path}"])

      # Nuitka较新版本不支持传统的版本文件参数，暂时注释
    # 版本信息通过其他参数设置

    # 添加主脚本
    nuitka_args.append(MAIN_SCRIPT)

    print("[INFO] Nuitka 命令:")
    print(" ".join(nuitka_args))
    print("[INFO] 开始编译，这可能需要几分钟...")

    try:
        # 执行Nuitka编译
        result = subprocess.run(nuitka_args, check=True, capture_output=False)
        print("[OK] 编译完成！")
        return True

    except subprocess.CalledProcessError as e:
        print(f"[ERROR] 编译失败: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] 编译过程中发生错误: {e}")
        return False


def create_release_package():
    """创建发布包"""
    print("[INFO] 创建发布包...")

    release_dir = "release"
    if os.path.exists(release_dir):
        shutil.rmtree(release_dir)

    os.makedirs(release_dir, exist_ok=True)

    # 复制exe文件
    exe_path = os.path.join(OUTPUT_DIR, FINAL_EXE_NAME)
    if os.path.exists(exe_path):
        shutil.copy2(exe_path, release_dir)
        print(f"[OK] exe文件已复制到: {release_dir}")
    else:
        print(f"[ERROR] 找不到exe文件: {exe_path}")
        return False

    # 创建使用说明
    readme_content = f"""{PROJECT_NAME} 使用说明

版本: {read_version_from_config()}
开发者: {DEVELOPER}
联系邮箱: {EMAIL}

【运行说明】
1. 双击"{FINAL_EXE_NAME}"运行程序
2. 程序支持完整的键盘操作和屏幕阅读器
3. 支持的主要快捷键：
   - Ctrl+D: 检测最大页数
   - Ctrl+S: 开始提取
   - Ctrl+T: 停止提取
   - Ctrl+R: 保存结果
   - F1: 显示帮助

【注意事项】
1. 首次运行时，杀毒软件可能会误报，请添加信任
2. 程序会在同目录创建logs文件夹记录日志
3. 提取结果可以保存到任意位置

【功能特点】
[支持] 完全支持视障用户使用
[支持] 自动检测页面数量
[支持] 智能链接提取
[支持] 进度实时显示
[支持] 错误友好提示

如果遇到问题，请联系：{EMAIL}

祝您使用愉快！
"""

    with open(os.path.join(release_dir, "使用说明.txt"), "w", encoding="utf-8") as f:
        f.write(readme_content)

    # 创建杀毒软件白名单说明
    whitelist_content = f"""关于杀毒软件误报的说明

尊敬的用户：

由于本程序是使用Nuitka技术打包的可执行文件，
部分杀毒软件可能会出现误报，这是正常现象。

【解决方案】
1. 将程序添加到杀毒软件的信任列表/白名单
2. 或暂时关闭实时保护进行安装
3. 本程序绝对安全，不含任何恶意代码

【技术说明】
- 使用Nuitka官方工具打包
- 包含完整的源代码
- 经过严格测试
- 支持无障碍功能

如有疑虑，请联系开发者：{EMAIL}

感谢您的理解与支持！
"""

    with open(os.path.join(release_dir, "杀毒软件说明.txt"), "w", encoding="utf-8") as f:
        f.write(whitelist_content)

    print("[OK] 发布包创建完成")
    return True


def cleanup():
    """清理临时文件"""
    print("[INFO] 清理临时文件...")

    files_to_clean = ["version_info.txt", ICON_FILE]
    dirs_to_clean = [BUILD_DIR]

    for file in files_to_clean:
        if os.path.exists(file):
            try:
                os.remove(file)
                print(f"[OK] 删除临时文件: {file}")
            except Exception as e:
                print(f"[ERROR] 删除文件失败 {file}: {e}")

    for dir in dirs_to_clean:
        if os.path.exists(dir):
            try:
                shutil.rmtree(dir)
                print(f"[OK] 删除临时目录: {dir}")
            except Exception as e:
                print(f"[ERROR] 删除目录失败 {dir}: {e}")


def main():
    """主函数"""
    print("=" * 60)
    print(f"{PROJECT_NAME} - Nuitka 打包工具")
    print("=" * 60)

    # 检查环境
    if not check_dependencies():
        print("[ERROR] 环境检查失败，请解决上述问题后重试")
        return False

    # 检查主脚本
    if not os.path.exists(MAIN_SCRIPT):
        print(f"[ERROR] 找不到主脚本文件: {MAIN_SCRIPT}")
        return False

    # 开始打包
    try:
        if build_executable():
            if create_release_package():
                print("\n" + "=" * 60)
                print("[SUCCESS] 打包完成！")
                print("=" * 60)
                print(f"输出目录: {OUTPUT_DIR}")
                print(f"发布目录: release")
                print(f"exe文件: {os.path.join('release', FINAL_EXE_NAME)}")
                print("\n您可以将整个release文件夹分发给用户使用。")
                return True
            else:
                print("[ERROR] 发布包创建失败")
                return False
        else:
            print("[ERROR] 编译失败")
            return False

    except KeyboardInterrupt:
        print("\n[INFO] 用户中断打包过程")
        return False
    except Exception as e:
        print(f"\n[ERROR] 打包过程中发生未预期的错误: {e}")
        return False
    finally:
        # 清理临时文件
        cleanup()


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)