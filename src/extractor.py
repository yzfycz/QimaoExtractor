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
        """生成指定页码的URL"""
        base = base_url.strip()
        if not base.endswith('/'):
            base += '/'

        # 支持多种URL格式
        # 格式1: /shuku/a-206-a-a-a-a-1-click-{page}/
        # 格式2: /shuku/a-206-a-a-a-a-click-{page}/

        # 尝试匹配格式1: ...-数字-click-数字/
        pattern1 = r'^(.*?)-(\d+)-click-(\d+)(?:/)?$'
        match1 = re.match(pattern1, base.rstrip('/'))
        if match1:
            # 格式1: 保持中间的数字，修改最后的页码
            base_part = f"{match1.group(1)}-{match1.group(2)}-click-{page_num}/"
            return base_part

        # 尝试匹配格式2: ...-click-数字/
        pattern2 = r'^(.*?)-click-(\d+)(?:/)?$'
        match2 = re.match(pattern2, base.rstrip('/'))
        if match2:
            # 格式2: 直接修改页码
            base_part = f"{match2.group(1)}-click-{page_num}/"
            return base_part

        # 如果没有匹配到任何格式，尝试简单替换
        if '-click-' in base:
            # 替换click后面的数字
            base_part = re.sub(r'-click-\d+', f'-click-{page_num}', base.rstrip('/')) + '/'
            return base_part
        else:
            # 如果没有click部分，直接添加页码
            base_part = base.rstrip('/') + f'-{page_num}/'
            return base_part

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

            # 使用正则表达式提取链接
            pattern = r'href="(https://www\.qimao\.com/shuku/\d+/"?)"'
            links = re.findall(pattern, response.text)
            self.logger.debug(f"正则匹配找到 {len(links)} 个原始链接")

            # 去重并清理
            unique_links = list(set(link.rstrip('"') for link in links))
            self.logger.debug(f"去重后剩余 {len(unique_links)} 个链接")

            # 过滤掉重复的ID（保留完整的URL）
            seen_ids = set()
            final_links = []
            for link in unique_links:
                book_id = re.search(r'shuku/(\d+)', link)
                if book_id and book_id.group(1) not in seen_ids:
                    seen_ids.add(book_id.group(1))
                    final_links.append(link)

            self.logger.info(f"页面 {url} 提取完成: 找到 {len(final_links)} 个有效链接")
            return final_links

        except Exception as e:
            error_msg = f"提取页面 {url} 失败：{str(e)}"
            self.logger.error(error_msg)
            log_exception(e, f"页面链接提取失败: {url}")
            if self.on_error:
                self.on_error(error_msg)
            return []

    def detect_max_pages(self, base_url):
        """检测最大页数"""
        start_time = time.time()
        try:
            self.logger.info(f"开始检测最大页数: {base_url}")
            if self.on_status:
                self.on_status("正在检测最大页数...")

            # 确保URL格式正确
            url = base_url.strip()
            if not url.endswith('/'):
                url += '/'

            # 获取第一页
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

            # 使用更精确的正则表达式匹配页码
            # 查找所有页码（包括省略号）
            page_matches = re.findall(r'page-btn num.*?>(\d+|\.\.\.)<', response.text)
            self.logger.debug(f"正则匹配找到页码元素: {page_matches}")

            # 过滤掉省略号，只取数字页码
            numeric_pages = [int(page) for page in page_matches if page.isdigit()]
            self.logger.debug(f"数字页码: {numeric_pages}")

            if numeric_pages:
                # 如果找到数字页码，取最大值
                max_page_from_nav = max(numeric_pages)
                self.logger.info(f"通过导航栏检测到最大页数: {max_page_from_nav}")
                if self.on_status:
                    self.on_status(f"检测完成，最大页数：{max_page_from_nav}")
                return max_page_from_nav

            # 备用方法：检查是否有下一页按钮来判断是否只有一页
            if 'class="next-btn page-btn txt"' not in response.text:
                self.logger.info("未找到下一页按钮，判断为单页")
                if self.on_status:
                    self.on_status("检测完成，最大页数：1")
                return 1

            # 如果仍然找不到，尝试测试第二页是否存在
            test_url = self.generate_page_url(base_url, 2)
            self.logger.debug(f"备用方法：测试第二页是否存在: {test_url}")
            try:
                test_response = requests.get(test_url, headers=self.get_headers(), timeout=5)
                if test_response.status_code == 200 and 'page-btn num active"' in test_response.text:
                    self.logger.info("第二页存在，判断最大页数为2")
                    if self.on_status:
                        self.on_status("检测完成，最大页数：2")
                    return 2
                else:
                    self.logger.debug(f"第二页测试失败: 状态码 {test_response.status_code}")
            except Exception as test_error:
                self.logger.debug(f"第二页测试异常: {test_error}")

            # 如果没有找到分页信息，默认为1页
            self.logger.warning("未检测到分页信息，使用默认值1")
            if self.on_status:
                self.on_status("未检测到分页信息，默认为1页")
            return 1

        except Exception as e:
            error_msg = f"检测最大页数失败：{str(e)}"
            self.logger.error(error_msg)
            log_exception(e, f"检测最大页数失败: {base_url}")
            if self.on_error:
                self.on_error(error_msg)
            return 1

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
                    self.logger.debug(f"处理第 {page_num}/{total_pages} 页: {page_url}")

                    # 提取链接
                    page_links = self.extract_links_from_page(page_url)

                    # 添加到结果中
                    new_links_count = 0
                    for link in page_links:
                        if link not in all_links:
                            all_links.append(link)
                            new_links_count += 1

                    processed_pages += 1

                    # 记录提取进度
                    log_extraction_progress(processed_pages, total_pages, page_url, page_links)
                    self.logger.debug(f"页面 {page_num} 提取完成: 找到 {len(page_links)} 个链接，其中 {new_links_count} 个为新链接")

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