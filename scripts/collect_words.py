#!/usr/bin/env python3
"""
单词收集脚本
用于接收和存储用户输入的单词和句子
"""

import json
import sys
import re
from datetime import datetime
from pathlib import Path
from generate_daily_study import save_daily_words

def parse_input(text):
    """解析用户输入，识别单词和句子"""
    words = []
    sentences = []
    
    # 简单的启发式规则来区分单词和句子
    lines = text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 如果包含空格且长度较长，可能是句子
        if ' ' in line and len(line) > 10:
            sentences.append({
                "sentence": line,
                "translation": "",
                "context": "",
                "timestamp": datetime.now().isoformat()
            })
        else:
            # 可能是单词
            words.append({
                "word": line,
                "definition": "",
                "pronunciation": "",
                "example_sentences": [],
                "timestamp": datetime.now().isoformat()
            })
    
    return {"words": words, "sentences": sentences}

def collect_words(input_text, date_str=None):
    """收集单词和句子"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 解析输入
    data = parse_input(input_text)
    
    # 保存数据
    save_daily_words(data, date_str)
    
    # 返回统计信息
    return {
        "words_count": len(data['words']),
        "sentences_count": len(data['sentences']),
        "date": date_str
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python collect_words.py '单词或句子'")
        sys.exit(1)
    
    input_text = sys.argv[1]
    result = collect_words(input_text)
    
    print(f"已收集 {result['words_count']} 个单词，{result['sentences_count']} 个句子")
    print("已收到")

