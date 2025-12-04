# -*- coding: utf-8 -*-
"""
链接提取功能模块
"""

import requests
import re
import time
import threading
import os
from datetime import datetime
from urllib.parse import urlparse, urljoin
from .logger_config import get_logger, log_exception, log_web_request, log_extraction_progress, log_file_operation


class LinkExtractor:
    """链接提取器"""

    def __init__(self, on_progress=None, on_status=None, on_complete=None, on_error=None):
        self.logger = get_logger("extractor")
        self.logger.info("初始化链接提取器")

        self.on_progress = on_progress
        self.on_status = on_status
        self.on_complete = on_complete
        self.on_error = on_error
        self.is_running = False
        self.extracted_links = []

        self.logger.debug(f"回调函数设置 - 进度: {on_progress is not None}, 状态: {on_status is not None}, 完成: {on_complete is not None}, 错误: {on_error is not None}")

    def get_headers(self):
        """获取请求头"""
        return {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

    def generate_page_url(self, base_url, page_num):
        """生成指定页码的URL

        支持七猫网站所有排序方式的URL格式：
        - 按点击量: ...-数字-click-页码/
        - 按总字数: ...-数字-words_num-页码/
        - 最近更新: ...-数字-update_time-页码/
        - 按收藏数: ...-数字-favorite_uv-页码/
        - 简化格式: ...-排序方式-页码/
        """
        base = base_url.strip()
        if not base.endswith('/'):
            base += '/'

        # 优先级1: 通用格式 -数字-排序方式-页码/
        # 支持: click, update_time, words_num, favorite_uv
        pattern_general = r'^(.*?)-(\d+)-(click|update_time|words_num|favorite_uv)-(\d+)(?:/)?$'
        match_general = re.match(pattern_general, base.rstrip('/'))
        if match_general:
            # 保持所有参数，只替换最后的页码
            base_part = f"{match_general.group(1)}-{match_general.group(2)}-{match_general.group(3)}-{page_num}/"
            self.logger.debug(f"通用格式匹配: {base.rstrip('/')} -> {base_part.strip('/')}")
            return base_part

        # 优先级2: 简化格式 -排序方式-页码/
        # 主要处理 update_time 等简化格式
        pattern_simple = r'^(.*?)-(click|update_time|words_num|favorite_uv)-(\d+)(?:/)?$'
        match_simple = re.match(pattern_simple, base.rstrip('/'))
        if match_simple:
            # 保持排序方式，替换页码
            base_part = f"{match_simple.group(1)}-{match_simple.group(2)}-{page_num}/"
            self.logger.debug(f"简化格式匹配: {base.rstrip('/')} -> {base_part.strip('/')}")
            return base_part

        # 优先级3: 兼容旧的特定格式
        # ...-数字-click-数字/ 格式（已由通用格式处理，保留作为备用）
        pattern_legacy = r'^(.*?)-(\d+)-click-(\d+)(?:/)?$'
        match_legacy = re.match(pattern_legacy, base.rstrip('/'))
        if match_legacy:
            base_part = f"{match_legacy.group(1)}-{match_legacy.group(2)}-click-{page_num}/"
            self.logger.debug(f"兼容格式匹配: {base.rstrip('/')} -> {base_part.strip('/')}")
            return base_part

        # 优先级4: 最后的备用方案 - 简单替换
        self.logger.warning(f"未匹配到已知URL格式，尝试简单替换: {base}")
        if any(sort_type in base for sort_type in ['-click-', '-update_time-', '-words_num-', '-favorite_uv-']):
            # 尝试替换任何已知的排序方式后的数字
            base_part = re.sub(r'-(click|update_time|words_num|favorite_uv)-\d+',
                             lambda m: f"-{m.group(1)}-{page_num}", base.rstrip('/')) + '/'
            self.logger.info(f"备用方案成功: {base_part.strip('/')}")
            return base_part
        else:
            # 完全未知的格式，返回None让调用者处理
            error_msg = f"无法识别的URL格式: {base}，支持的排序方式: click, update_time, words_num, favorite_uv"
            self.logger.error(error_msg)
            return None

    def extract_links_from_page(self, url):
        """从单个页面提取链接"""
        start_time = time.time()
        try:
            self.logger.debug(f"开始提取页面: {url}")
            if self.on_status:
                self.on_status(f"正在提取：{url}")

            response = requests.get(url, headers=self.get_headers(), timeout=10)
            response_time = time.time() - start_time

            # 检查响应状态
            if response.status_code != 200:
                error_msg = f"HTTP错误：{response.status_code}"
                self.logger.error(f"页面请求失败: {url} - {error_msg}")
                log_web_request(url, "GET", response.status_code, response_time, error_msg)
                raise Exception(error_msg)

            self.logger.debug(f"页面请求成功: {url} - 状态码: {response.status_code}, 耗时: {response_time:.3f}s")
            log_web_request(url, "GET", response.status_code, response_time)

            # 使用正则表达式提取链接（支持标准格式和异常格式）
            # 匹配：/shuku/数字/ 和 /shuku/数字_数字/ 格式
            pattern = r'href="(https://www\.qimao\.com/shuku/\d+(?:_\d+)?/"?)"'
            links = re.findall(pattern, response.text)
            self.logger.debug(f"正则匹配找到 {len(links)} 个原始链接")

            # 清理并标准化链接格式（保留去重，因为页面内可能有重复）
            unique_links = []
            seen_links = set()

            for link in links:
                clean_link = link.rstrip('"')
                # 确保链接以/结尾
                if not clean_link.endswith('/'):
                    clean_link += '/'
                # 只在当前页面内去重
                if clean_link not in seen_links:
                    seen_links.add(clean_link)
                    unique_links.append(clean_link)

            self.logger.debug(f"页面内去重后剩余 {len(unique_links)} 个链接")
            self.logger.info(f"页面 {url} 提取完成: 找到 {len(unique_links)} 个有效链接")
            return unique_links

        except Exception as e:
            error_msg = f"提取页面 {url} 失败：{str(e)}"
            self.logger.error(error_msg)
            log_exception(e, f"页面链接提取失败: {url}")
            if self.on_error:
                self.on_error(error_msg)
            return []

    def detect_max_pages(self, base_url):
        """检测最大页数

        优化策略：
        1. 优先从页面导航栏提取最大页码
        2. 备用方法：检查分页组件存在性
        3. 最后备用：测试第二页是否存在
        4. 增强错误处理和日志记录
        """
        start_time = time.time()
        try:
            self.logger.info(f"开始检测最大页数: {base_url}")
            if self.on_status:
                self.on_status("正在检测最大页数...")

            # 确保URL格式正确
            url = base_url.strip()
            if not url.endswith('/'):
                url += '/'

            # 获取第一页内容
            response = requests.get(url, headers=self.get_headers(), timeout=10)
            response_time = time.time() - start_time
            response.encoding = 'utf-8'

            if response.status_code != 200:
                error_msg = f"检测页数失败：HTTP {response.status_code}"
                self.logger.error(f"页面请求失败: {url} - {error_msg}")
                log_web_request(url, "GET", response.status_code, response_time, error_msg)
                raise Exception(error_msg)

            self.logger.debug(f"检测页数请求成功: {url} - 耗时: {response_time:.3f}s")
            log_web_request(url, "GET", response.status_code, response_time)

            # 方法1: 从页面导航栏提取页码（主要方法）
            # 匹配七猫分页组件的页码
            page_patterns = [
                r'page-btn num.*?>(\d+)<',           # 标准页码按钮
                r'class="page-btn num[^>]*>(\d+)<',    # 另一种页码格式
                r'data-page="(\d+)"',                  # data属性页码
                r'"page":(\d+)',                       # JSON中的页码
            ]

            all_page_numbers = []
            for pattern in page_patterns:
                matches = re.findall(pattern, response.text)
                all_page_numbers.extend([int(page) for page in matches if page.isdigit()])

            if all_page_numbers:
                # 去重并排序
                unique_pages = sorted(list(set(all_page_numbers)))
                max_page = max(unique_pages)
                self.logger.info(f"通过导航栏检测到页码: {unique_pages[:10]}{'...' if len(unique_pages) > 10 else ''}，最大页数: {max_page}")
                if self.on_status:
                    self.on_status(f"检测完成，最大页数：{max_page}")
                return max_page

            # 方法2: 检查分页组件存在性
            pagination_indicators = [
                'qm-page-number-list',           # 七猫分页列表
                'class="next-btn page-btn',      # 下一页按钮
                'page-btn num',                  # 页码按钮
                'page-number-item',              # 页码项
            ]

            has_pagination = any(indicator in response.text for indicator in pagination_indicators)

            if not has_pagination:
                self.logger.info("未找到分页组件，判断为单页")
                if self.on_status:
                    self.on_status("检测完成，最大页数：1")
                return 1

            # 方法3: 测试第二页是否存在（备用验证）
            test_url = self.generate_page_url(base_url, 2)
            if test_url is None:
                # 如果无法生成第二页URL，可能是格式问题
                self.logger.warning("无法生成第二页URL，可能是URL格式不支持，默认设为1页")
                if self.on_status:
                    self.on_status("检测完成，最大页数：1（URL格式限制）")
                return 1

            self.logger.debug(f"备用方法：测试第二页是否存在: {test_url}")
            try:
                test_response = requests.get(test_url, headers=self.get_headers(), timeout=5)
                if test_response.status_code == 200:
                    # 检查第二页是否真的不同于第一页
                    if test_response.text != response.text:
                        # 简单检查：第二页是否包含分页信息
                        if any(indicator in test_response.text for indicator in pagination_indicators):
                            self.logger.info("第二页存在且有效，至少有2页")
                            # 尝试从第二页检测最大页码
                            page_matches = re.findall(r'page-btn num.*?>(\d+)<', test_response.text)
                            if page_matches:
                                max_from_page2 = max([int(p) for p in page_matches if p.isdigit()])
                                self.logger.info(f"从第二页检测到最大页数: {max_from_page2}")
                                if self.on_status:
                                    self.on_status(f"检测完成，最大页数：{max_from_page2}")
                                return max_from_page2
                            else:
                                # 有第二页但无法检测确切页数，保守估计
                                if self.on_status:
                                    self.on_status("检测完成，最大页数：2+（无法精确检测）")
                                return 10  # 保守估计
                        else:
                            self.logger.debug("第二页缺少分页组件，可能只有1页")
                    else:
                        self.logger.debug("第二页内容与第一页相同，可能只有1页")
                else:
                    self.logger.debug(f"第二页请求失败: 状态码 {test_response.status_code}")
            except Exception as test_error:
                self.logger.debug(f"第二页测试异常: {test_error}")

            # 如果所有方法都失败，使用保守默认值
            self.logger.warning("无法精确检测页数，使用默认值10")
            if self.on_status:
                self.on_status("检测完成，最大页数：10（默认值）")
            return 10

        except Exception as e:
            error_msg = f"检测最大页数失败：{str(e)}"
            self.logger.error(error_msg)
            log_exception(e, f"检测最大页数失败: {base_url}")
            if self.on_error:
                self.on_error(error_msg)
            # 出错时返回保守值而不是1，避免低估页数
            return 10

    def start_extraction(self, base_url, start_page, end_page):
        """开始提取"""
        if self.is_running:
            self.logger.warning("提取已在进行中，忽略重复请求")
            return

        self.logger.info(f"开始提取链接: {base_url} (第{start_page}页到第{end_page}页)")
        self.is_running = True
        self.extracted_links = []

        def extract():
            try:
                total_pages = end_page - start_page + 1
                all_links = []
                processed_pages = 0
                start_time = time.time()

                self.logger.info(f"总共需要处理 {total_pages} 页")

                for page_num in range(start_page, end_page + 1):
                    if not self.is_running:
                        self.logger.info("提取被用户中断")
                        break

                    # 生成页面URL
                    page_url = self.generate_page_url(base_url, page_num)
                    if page_url is None:
                        error_msg = f"无法生成第 {page_num} 页的URL，可能是URL格式不支持: {base_url}"
                        self.logger.error(error_msg)
                        # 继续处理下一页而不是全部失败
                        processed_pages += 1
                        continue

                    self.logger.debug(f"处理第 {page_num}/{total_pages} 页: {page_url}")

                    # 提取链接
                    page_links = self.extract_links_from_page(page_url)

                    # 直接添加所有链接（去除跨页面去重）
                    all_links.extend(page_links)
                    new_links_count = len(page_links)

                    processed_pages += 1

                    # 记录提取进度
                    log_extraction_progress(processed_pages, total_pages, page_url, page_links)
                    self.logger.debug(f"页面 {page_num} 提取完成: 找到 {len(page_links)} 个链接")

                    # 更新进度
                    if self.on_progress:
                        progress = (processed_pages / total_pages) * 100
                        self.on_progress(progress, processed_pages, total_pages)

                    # 延时避免请求过快
                    time.sleep(1)

                self.extracted_links = all_links
                total_time = time.time() - start_time

                self.logger.info(f"提取完成: 处理了 {processed_pages}/{total_pages} 页，共找到 {len(all_links)} 个唯一链接，耗时 {total_time:.2f} 秒")

                if self.on_complete:
                    self.on_complete(all_links, processed_pages, total_pages)

            except Exception as e:
                error_msg = f"提取过程中出错：{str(e)}"
                self.logger.error(error_msg)
                log_exception(e, "批量链接提取过程异常")
                if self.on_error:
                    self.on_error(error_msg)
            finally:
                self.is_running = False
                self.logger.debug("提取线程结束")

        # 在新线程中执行提取
        self.logger.debug("启动提取线程")
        threading.Thread(target=extract, daemon=True).start()

    def stop_extraction(self):
        """停止提取"""
        self.logger.info("用户请求停止提取")
        self.is_running = False

    def save_results(self, links=None, filename=None):
        """保存结果到文件"""
        try:
            if links is None:
                links = self.extracted_links

            if not links:
                raise Exception("没有可保存的结果")

            self.logger.info(f"开始保存 {len(links)} 个链接到文件")

            # 生成文件名
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"qimao_links_{timestamp}.txt"

            # 确保输出目录存在
            output_dir = "output"
            if not os.path.exists(output_dir):
                self.logger.debug(f"创建输出目录: {output_dir}")
                os.makedirs(output_dir)

            file_path = os.path.join(output_dir, filename)
            self.logger.debug(f"保存路径: {file_path}")

            # 保存文件
            start_time = time.time()
            with open(file_path, 'w', encoding='utf-8') as f:
                for i, link in enumerate(links):
                    f.write(link + '\n')
                    if (i + 1) % 100 == 0:
                        self.logger.debug(f"已写入 {i + 1}/{len(links)} 个链接")

            save_time = time.time() - start_time
            file_size = os.path.getsize(file_path)

            self.logger.info(f"文件保存成功: {file_path} ({len(links)} 行, {file_size} 字节, 耗时 {save_time:.3f}s)")
            log_file_operation("写入", file_path, True)

            return file_path

        except Exception as e:
            error_msg = f"保存结果失败: {str(e)}"
            self.logger.error(error_msg)
            log_exception(e, "保存链接结果失败")
            log_file_operation("写入", file_path if 'file_path' in locals() else "未知", False, str(e))
            raise

    def validate_url(self, url):
        """验证URL格式"""
        try:
            self.logger.debug(f"验证URL格式: {url}")
            parsed = urlparse(url)
            is_valid = all([
                parsed.scheme in ['http', 'https'],
                parsed.netloc == 'www.qimao.com',
                '/shuku/' in parsed.path
            ])

            if is_valid:
                self.logger.debug(f"URL格式验证通过: {url}")
            else:
                self.logger.warning(f"URL格式验证失败: {url}")
                self.logger.debug(f"  - scheme: {parsed.scheme}")
                self.logger.debug(f"  - netloc: {parsed.netloc}")
                self.logger.debug(f"  - path: {parsed.path}")

            return is_valid

        except Exception as e:
            self.logger.error(f"URL验证异常: {url} - {str(e)}")
            return False