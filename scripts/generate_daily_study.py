#!/usr/bin/env python3
"""
每日学习资料生成脚本
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

def load_config():
    """加载配置文件"""
    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_daily_words(date_str):
    """加载指定日期的单词数据"""
    config = load_config()
    data_path = Path(__file__).parent.parent / config['system']['data_path']
    file_path = data_path / f"{date_str}.json"
    
    if not file_path.exists():
        return {"words": [], "sentences": []}
    
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def format_words_section(words):
    """格式化单词部分"""
    if not words:
        return "今天没有收集到新单词。"
    
    sections = []
    for i, word in enumerate(words, 1):
        section = f"""### {i}. {word['word']}

**发音**: {word.get('pronunciation', '待补充')}

**词义**: {word.get('definition', '待补充')}

**例句**:
"""
        for j, sentence in enumerate(word.get('example_sentences', []), 1):
            section += f"{j}. {sentence}\n"
        
        sections.append(section)
    
    return "\n".join(sections)

def format_sentences_section(sentences):
    """格式化句子部分"""
    if not sentences:
        return "今天没有收集到新句子。"
    
    sections = []
    for i, sentence in enumerate(sentences, 1):
        section = f"""### {i}. {sentence['sentence']}

**翻译**: {sentence.get('translation', '待补充')}

**语境**: {sentence.get('context', '待补充')}
"""
        sections.append(section)
    
    return "\n".join(sections)

def generate_daily_study(date_str=None):
    """生成每日学习资料"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 加载数据
    data = load_daily_words(date_str)
    
    # 加载模板
    template_path = Path(__file__).parent.parent / "templates" / "daily_study_template.md"
    with open(template_path, 'r', encoding='utf-8') as f:
        template = f.read()
    
    # 格式化内容
    words_section = format_words_section(data['words'])
    sentences_section = format_sentences_section(data['sentences'])
    
    # 替换模板变量
    content = template.format(
        date=date_str,
        words_section=words_section,
        sentences_section=sentences_section,
        word_count=len(data['words']),
        sentence_count=len(data['sentences'])
    )
    
    # 确定输出路径
    config = load_config()
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    week_number = date_obj.isocalendar()[1]
    
    output_dir = Path(__file__).parent.parent / config['system']['output_path'] / f"week-{week_number:02d}"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / f"daily_study_{date_str}.md"
    
    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"每日学习资料已生成: {output_file}")
    return output_file

def save_daily_words(words_data, date_str=None):
    """保存每日单词数据"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    config = load_config()
    data_path = Path(__file__).parent.parent / config['system']['data_path']
    data_path.mkdir(parents=True, exist_ok=True)
    
    file_path = data_path / f"{date_str}.json"
    
    # 如果文件已存在，合并数据
    if file_path.exists():
        with open(file_path, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
        
        existing_data['words'].extend(words_data.get('words', []))
        existing_data['sentences'].extend(words_data.get('sentences', []))
        words_data = existing_data
    
    # 添加时间戳
    words_data['date'] = date_str
    words_data['last_updated'] = datetime.now().isoformat()
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(words_data, f, ensure_ascii=False, indent=2)
    
    print(f"单词数据已保存: {file_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        date_str = sys.argv[1]
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    generate_daily_study(date_str)

