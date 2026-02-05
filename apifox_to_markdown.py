#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Apifox JSON to Markdown Converter
将 Apifox 导出的 JSON 文档转换为 Markdown 格式

功能:
1. 保留目录的上下级关系
2. 解码 HTML 十六进制实体 (如 &#x5DF2;)
3. 处理特殊的 Apifox 链接格式
4. 生成结构清晰的 Markdown 文档
"""

import json
import re
import html
import os
import sys
from datetime import datetime
from pathlib import Path


class ApifoxToMarkdownConverter:
    """Apifox JSON 到 Markdown 转换器"""
    
    def __init__(self, json_file_path: str):
        self.json_file_path = json_file_path
        self.output_lines = []
        self.page_id_to_name = {}  # 用于解析内部链接
        
    def load_json(self) -> dict:
        """加载 JSON 文件"""
        with open(self.json_file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def decode_html_entities(self, text: str) -> str:
        """
        解码 HTML 实体，包括十六进制格式如 &#x5DF2;
        """
        if not text:
            return text
        
        # 先使用 html.unescape 处理标准 HTML 实体
        text = html.unescape(text)
        
        # 处理可能遗漏的十六进制实体 &#xXXXX;
        def hex_entity_replacer(match):
            hex_code = match.group(1)
            try:
                return chr(int(hex_code, 16))
            except (ValueError, OverflowError):
                return match.group(0)
        
        text = re.sub(r'&#x([0-9A-Fa-f]+);', hex_entity_replacer, text)
        
        # 处理十进制实体 &#NNNN;
        def dec_entity_replacer(match):
            dec_code = match.group(1)
            try:
                return chr(int(dec_code))
            except (ValueError, OverflowError):
                return match.group(0)
        
        text = re.sub(r'&#(\d+);', dec_entity_replacer, text)
        
        return text
    
    def process_apifox_links(self, content: str) -> str:
        """
        处理 Apifox 内部链接格式
        将 apifox://link/pages/XXXXX 转换为文档内的锚点链接
        """
        def link_replacer(match):
            page_id = match.group(1)
            if page_id in self.page_id_to_name:
                page_name = self.page_id_to_name[page_id]
                # 创建锚点链接
                anchor = page_name.lower().replace(' ', '-').replace('/', '-')
                return f"#{anchor}"
            return match.group(0)
        
        content = re.sub(r'apifox://link/pages/(\d+)', link_replacer, content)
        return content
    
    def process_content(self, content: str) -> str:
        """
        处理文档内容
        1. 解码 HTML 实体
        2. 处理内部链接
        3. 转换特殊标记
        """
        if not content:
            return ""
        
        # 解码 HTML 实体
        content = self.decode_html_entities(content)
        
        # 处理 Apifox 内部链接
        content = self.process_apifox_links(content)
        
        # 转换 Apifox 特殊标记为标准 Markdown
        # :::info[...] -> blockquote 信息块
        content = re.sub(r':::info\[.*?\]\n', '> **INFO:** ', content)
        content = re.sub(r':::tip\[.*?\]\n', '> **TIP:** ', content)
        content = re.sub(r':::warning\[.*?\]\n', '> **WARNING:** ', content)
        content = re.sub(r':::caution\[.*?\]\n', '> **CAUTION:** ', content)
        content = re.sub(r':::highlight\s+\w+\s*\n', '> ', content)
        content = re.sub(r':::\n', '\n', content)
        
        # 处理 <Steps> 和 <Step> 标签
        content = re.sub(r'<Steps>', '', content)
        content = re.sub(r'</Steps>', '', content)
        content = re.sub(r'<Step\s+title="([^"]*)">', r'\n#### \1\n', content)
        content = re.sub(r'</Step>', '', content)
        
        # 处理 <details> 和 <summary> 标签 - 保留为 HTML (Markdown 支持)
        # 这些标签在大多数 Markdown 渲染器中可以正常工作
        
        # 处理 <sub> 标签
        content = re.sub(r'<sub>([^<]*)</sub>', r'*\1*', content)
        
        # 处理 <TipInfo> 等自定义标签
        content = re.sub(r'<TipInfo>([^<]*)</TipInfo>', r'> **TIP:** \1', content)
        
        # 移除 HTML 锚点标签 <a href="#xxx" id="xxx"></a>
        # 这些是 Apifox 生成的锚点，在纯 Markdown 中不需要
        content = re.sub(r'\s*<a\s+href="#[^"]*"\s+id="[^"]*"\s*>\s*</a>', '', content)
        content = re.sub(r'\s*<a\s+id="[^"]*"\s+href="#[^"]*"\s*>\s*</a>', '', content)
        
        return content
    
    def build_page_id_map(self, data: dict):
        """
        构建页面 ID 到名称的映射，用于处理内部链接
        """
        def traverse_items(items):
            for item in items:
                if 'id' in item and 'name' in item:
                    self.page_id_to_name[str(item['id'])] = item['name']
        
        def traverse_children(children):
            for child in children:
                if 'items' in child:
                    traverse_items(child['items'])
                if 'children' in child:
                    traverse_children(child['children'])
        
        if 'docCollection' in data:
            for doc in data['docCollection']:
                if 'children' in doc:
                    traverse_children(doc['children'])
                if 'items' in doc:
                    traverse_items(doc['items'])
    
    def process_folder(self, folder: dict, level: int = 1):
        """
        递归处理文件夹
        
        Args:
            folder: 文件夹数据
            level: 当前层级 (用于生成标题级别)
        """
        folder_name = folder.get('name', '')
        
        # 跳过根目录标题
        if folder_name and folder_name != '根目录':
            heading = '#' * min(level, 6)
            self.output_lines.append(f"\n{heading} {folder_name}\n")
        
        # 处理当前文件夹下的文档项
        items = folder.get('items', [])
        for item in items:
            self.process_item(item, level + 1 if folder_name != '根目录' else level)
        
        # 递归处理子文件夹
        children = folder.get('children', [])
        for child in children:
            self.process_folder(child, level + 1 if folder_name != '根目录' else level)
    
    def process_item(self, item: dict, level: int):
        """
        处理单个文档项
        
        Args:
            item: 文档项数据
            level: 当前层级
        """
        name = item.get('name', '')
        content = item.get('content', '')
        
        if not name:
            return
        
        # 生成标题
        heading = '#' * min(level, 6)
        self.output_lines.append(f"\n{heading} {name}\n")
        
        # 处理内容
        if content:
            processed_content = self.process_content(content)
            self.output_lines.append(processed_content)
            self.output_lines.append("\n")
    
    def convert(self) -> str:
        """
        执行转换
        
        Returns:
            转换后的 Markdown 内容
        """
        data = self.load_json()
        
        # 构建页面 ID 映射
        self.build_page_id_map(data)
        
        # 获取项目信息
        project_name = data.get('info', {}).get('name', 'Apifox Document')
        
        # 生成文档头部
        self.output_lines.append(f"# {project_name}\n")
        self.output_lines.append(f"\n> 本文档由 Apifox JSON 自动转换生成\n")
        self.output_lines.append(f"> 转换时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # 生成目录
        self.output_lines.append("\n---\n")
        self.output_lines.append("\n## 目录\n")
        self.generate_toc(data)
        self.output_lines.append("\n---\n")
        
        # 处理文档集合
        if 'docCollection' in data:
            for doc in data['docCollection']:
                self.process_folder(doc, level=1)
        
        return '\n'.join(self.output_lines)
    
    def generate_toc(self, data: dict):
        """
        生成目录结构
        """
        def traverse_for_toc(folder, indent=0):
            name = folder.get('name', '')
            if name and name != '根目录':
                self.output_lines.append(f"{'  ' * indent}- **{name}**")
            
            # 列出文档项
            items = folder.get('items', [])
            for item in items:
                item_name = item.get('name', '')
                if item_name:
                    next_indent = indent + 1 if name != '根目录' else indent
                    self.output_lines.append(f"{'  ' * next_indent}- {item_name}")
            
            # 递归处理子文件夹
            children = folder.get('children', [])
            for child in children:
                next_indent = indent + 1 if name != '根目录' else indent
                traverse_for_toc(child, next_indent)
        
        if 'docCollection' in data:
            for doc in data['docCollection']:
                traverse_for_toc(doc)
    
    def save(self, output_path: str | None = None):
        """
        保存转换结果到文件
        
        Args:
            output_path: 输出文件路径，如果不指定则使用输入文件名
        """
        if output_path is None:
            base_name = Path(self.json_file_path).stem
            output_path = str(Path(self.json_file_path).parent / f"{base_name}.md")
        
        markdown_content = self.convert()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return output_path


def setup_logging(log_dir: str | None = None):
    """
    设置日志记录
    按日期分页写入日志文件
    """
    if log_dir is None:
        log_dir = os.path.dirname(os.path.abspath(__file__))
    
    log_dir = os.path.join(log_dir, 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, f"convert_{datetime.now().strftime('%Y-%m-%d')}.log")
    
    return log_file


def log_message(log_file: str, message: str):
    """写入日志消息"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"[{timestamp}] {message}\n")


def main():
    """主函数"""
    # 设置日志
    log_file = setup_logging()
    
    # 获取输入文件路径
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        # 默认使用当前目录下的 JSON 文件
        script_dir = os.path.dirname(os.path.abspath(__file__))
        json_files = list(Path(script_dir).glob("*.apifox.json"))
        if json_files:
            input_file = str(json_files[0])
        else:
            print("Usage: python apifox_to_markdown.py <input.json> [output.md]")
            print("Error: No .apifox.json file found in current directory")
            log_message(log_file, "ERROR: No input file specified and no .apifox.json found")
            sys.exit(1)
    
    # 获取输出文件路径
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        print(f"Error: Input file not found: {input_file}")
        log_message(log_file, f"ERROR: Input file not found: {input_file}")
        sys.exit(1)
    
    log_message(log_file, f"Starting conversion: {input_file}")
    
    try:
        # 创建转换器并执行转换
        converter = ApifoxToMarkdownConverter(input_file)
        output_path = converter.save(output_file)
        
        print(f"Conversion successful!")
        print(f"Input:  {input_file}")
        print(f"Output: {output_path}")
        
        log_message(log_file, f"SUCCESS: Converted {input_file} -> {output_path}")
        
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON file - {e}")
        log_message(log_file, f"ERROR: Invalid JSON - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        log_message(log_file, f"ERROR: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
