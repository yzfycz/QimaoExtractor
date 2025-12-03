#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包辅助工具
提供图标生成、版本管理等辅助功能
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont
import argparse


def create_book_icon(output_path="app_icon.ico", size=256):
    """创建书本主题的应用程序图标"""
    print(f"创建书本图标: {output_path}")

    # 创建指定尺寸的图像
    img = Image.new('RGBA', (size, size), (70, 130, 180, 255))  # 钢蓝色背景
    draw = ImageDraw.Draw(img)

    # 计算相对位置
    scale = size / 256.0

    # 绘制书本图标
    book_color = (255, 255, 255, 255)  # 白色书本

    # 书本封面
    cover_left = int(50 * scale)
    cover_top = int(60 * scale)
    cover_right = int(140 * scale)
    cover_bottom = int(180 * scale)
    draw.rectangle([cover_left, cover_top, cover_right, cover_bottom],
                  fill=book_color, outline=(0, 0, 0, 255), width=int(2 * scale))

    # 书本页边
    pages_left = int(140 * scale)
    pages_right = int(200 * scale)
    draw.rectangle([pages_left, cover_top, pages_right, cover_bottom],
                  fill=(245, 245, 245, 255), outline=(0, 0, 0, 255), width=int(2 * scale))

    # 书本装饰线
    line_start_y = int(80 * scale)
    line_end_y = int(170 * scale)
    line_spacing = int(15 * scale)
    line_left = int(155 * scale)
    line_right = int(185 * scale)

    for y in range(line_start_y, line_end_y, line_spacing):
        draw.line([line_left, y, line_right, y], fill=(200, 200, 200, 255), width=1)

    # 添加文字
    try:
        # 尝试使用系统字体
        font_size = int(24 * scale)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        try:
            # 备用字体
            font = ImageFont.truetype("simsun.ttc", font_size)
        except:
            # 默认字体
            font = ImageFont.load_default()

    # 绘制QIMAO文字
    text = "QIMAO"
    text_x = size // 2
    text_y = int(220 * scale)

    try:
        # 尝试计算文字边界框
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        text_x = (size - text_width) // 2
    except:
        # 如果计算失败，使用估计值
        text_x = size // 2 - len(text) * font_size // 4

    draw.text((text_x, text_y), text, fill=(255, 255, 255, 255), font=font)

    # 保存为多种尺寸的ICO文件
    sizes = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]
    scaled_sizes = [(s, s) for s in sizes]

    # 调整图像到最大尺寸
    max_size = max(size, 256)
    if size < 256:
        img = img.resize((max_size, max_size), Image.LANCZOS)

    img.save(output_path, format="ICO", sizes=scaled_sizes)
    print(f"✓ 图标创建完成: {output_path}")
    return output_path


def create_simple_icon(output_path="app_icon.ico", size=256, color=(70, 130, 180)):
    """创建简单的单色图标"""
    print(f"创建简单图标: {output_path}")

    # 创建单色图像
    img = Image.new('RGBA', (size, size), color)

    # 保存为ICO文件
    sizes = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]
    img.save(output_path, format="ICO", sizes=sizes)
    print(f"✓ 简单图标创建完成: {output_path}")
    return output_path


def verify_project_structure():
    """验证项目结构是否适合打包"""
    print("验证项目结构...")

    required_files = [
        "main.py",
        "src/__init__.py",
        "src/config.py",
        "src/accessible_gui.py",
        "src/extractor.py",
        "src/accessibility.py",
        "src/logger_config.py"
    ]

    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)

    if missing_files:
        print("× 缺少必要文件:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        return False
    else:
        print("✓ 项目结构验证通过")
        return True


def check_python_compatibility():
    """检查Python版本兼容性"""
    print("检查Python版本兼容性...")

    version_info = sys.version_info
    python_version = f"{version_info.major}.{version_info.minor}.{version_info.micro}"

    print(f"当前Python版本: {python_version}")

    if version_info >= (3, 13):
        print("✓ Python 3.13+ - 支持最新特性")
        return True
    elif version_info >= (3, 11):
        print("✓ Python 3.11+ - 推荐版本")
        return True
    elif version_info >= (3, 8):
        print("⚠ Python 3.8+ - 最小支持版本")
        return True
    else:
        print("× Python版本过低，需要3.8或更高版本")
        return False


def analyze_dependencies():
    """分析项目依赖"""
    print("分析项目依赖...")

    # 读取主要代码文件
    files_to_check = ["main.py"] + [
        os.path.join("src", f) for f in os.listdir("src") if f.endswith('.py')
    ]

    imported_modules = set()

    for file_path in files_to_check:
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                # 简单的import语句检测
                lines = content.split('\n')
                for line in lines:
                    line = line.strip()
                    if line.startswith('import '):
                        modules = line[7:].split(',')
                        for module in modules:
                            imported_modules.add(module.split('.')[0].strip())
                    elif line.startswith('from '):
                        parts = line.split(' import ')
                        if len(parts) >= 2:
                            imported_modules.add(parts[0][5:].split('.')[0].strip())

            except Exception as e:
                print(f"⚠ 无法分析文件 {file_path}: {e}")

    # 过滤掉标准库模块
    stdlib_modules = {'os', 'sys', 'time', 'threading', 'json', 'logging', 'datetime', 're', 'math', 'random'}
    external_modules = imported_modules - stdlib_modules

    print(f"✓ 发现外部依赖: {', '.join(sorted(external_modules))}")
    return external_modules


def optimize_for_packaging():
    """提供打包优化建议"""
    print("生成打包优化建议...")

    suggestions = []

    # 检查日志配置
    if os.path.exists("src/logger_config.py"):
        suggestions.append("✓ 日志配置文件存在")
        suggestions.append("  建议: 确保日志路径使用相对路径或用户目录")

    # 检查资源文件
    resource_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(('.txt', '.json', '.md', '.ico', '.png', '.jpg')):
                if not root.startswith(('.', '__pycache__', 'build', 'dist')):
                    resource_files.append(os.path.join(root, file))

    if resource_files:
        suggestions.append(f"✓ 发现资源文件: {len(resource_files)}个")
        suggestions.append("  建议: 确保所有资源文件都正确打包")

    # 检查配置文件
    if os.path.exists("src/config.py"):
        suggestions.append("✓ 配置文件存在")
        suggestions.append("  建议: 使用相对路径避免路径问题")

    # 检查GUI相关
    if os.path.exists("src/accessible_gui.py"):
        suggestions.append("✓ GUI文件存在")
        suggestions.append("  建议: 确保wxPython版本兼容性")

    print("\n优化建议:")
    for suggestion in suggestions:
        print(f"  {suggestion}")

    return suggestions


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="七猫小说提取器打包辅助工具")
    parser.add_argument("--create-icon", action="store_true", help="创建应用图标")
    parser.add_argument("--icon-type", choices=["book", "simple"], default="book", help="图标类型")
    parser.add_argument("--verify", action="store_true", help="验证项目结构")
    parser.add_argument("--check-deps", action="store_true", help="检查依赖")
    parser.add_argument("--optimize", action="store_true", help="生成优化建议")
    parser.add_argument("--all", action="store_true", help="执行所有检查")

    args = parser.parse_args()

    if args.all or args.create_icon:
        if args.icon_type == "book":
            create_book_icon()
        else:
            create_simple_icon()

    if args.all or args.verify:
        verify_project_structure()

    if args.all or args.check_deps:
        analyze_dependencies()

    if args.all or args.optimize:
        optimize_for_packaging()

    if not any([args.all, args.create_icon, args.verify, args.check_deps, args.optimize]):
        print("使用 --help 查看可用选项")
        print("使用 --all 执行所有检查和操作")


if __name__ == "__main__":
    main()