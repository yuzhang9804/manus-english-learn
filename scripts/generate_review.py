#!/usr/bin/env python3
"""
复习资料生成脚本
基于遗忘曲线生成复习内容
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
import random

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

def get_review_dates(current_date):
    """根据遗忘曲线获取需要复习的日期"""
    config = load_config()
    review_days = config['learning']['review_days']  # [1, 3, 7, 14, 30]
    
    review_dates = []
    current = datetime.strptime(current_date, "%Y-%m-%d")
    
    for days in review_days:
        review_date = current - timedelta(days=days)
        review_dates.append(review_date.strftime("%Y-%m-%d"))
    
    return review_dates

def collect_review_content(current_date):
    """收集需要复习的内容"""
    review_dates = get_review_dates(current_date)
    
    all_words = []
    all_sentences = []
    
    for date_str in review_dates:
        data = load_daily_words(date_str)
        if data['words'] or data['sentences']:
            all_words.extend([(word, date_str) for word in data['words']])
            all_sentences.extend([(sentence, date_str) for sentence in data['sentences']])
    
    return all_words, all_sentences

def format_yesterday_content(current_date):
    """格式化昨日学习内容"""
    yesterday = (datetime.strptime(current_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    data = load_daily_words(yesterday)
    
    if not data['words'] and not data['sentences']:
        return "昨日没有学习新内容。"
    
    content = f"### {yesterday} 学习内容\n\n"
    
    if data['words']:
        content += "**单词**:\n"
        for word in data['words']:
            content += f"- {word['word']}: {word.get('definition', '待补充')}\n"
        content += "\n"
    
    if data['sentences']:
        content += "**句子**:\n"
        for sentence in data['sentences']:
            content += f"- {sentence['sentence']}\n"
        content += "\n"
    
    return content

def format_previous_content(all_words, all_sentences):
    """格式化历史重点内容"""
    if not all_words and not all_sentences:
        return "暂无历史学习内容。"
    
    content = ""
    
    # 按日期分组
    date_groups = {}
    
    for word, date in all_words:
        if date not in date_groups:
            date_groups[date] = {"words": [], "sentences": []}
        date_groups[date]["words"].append(word)
    
    for sentence, date in all_sentences:
        if date not in date_groups:
            date_groups[date] = {"words": [], "sentences": []}
        date_groups[date]["sentences"].append(sentence)
    
    for date in sorted(date_groups.keys(), reverse=True):
        content += f"### {date}\n"
        
        if date_groups[date]["words"]:
            content += "**单词**: "
            words = [word['word'] for word in date_groups[date]["words"]]
            content += ", ".join(words) + "\n"
        
        if date_groups[date]["sentences"]:
            content += "**句子数量**: " + str(len(date_groups[date]["sentences"])) + "\n"
        
        content += "\n"
    
    return content

def format_words_review_section(all_words):
    """格式化单词复习部分"""
    if not all_words:
        return "暂无单词需要复习。"
    
    # 随机选择一些单词进行重点复习
    config = load_config()
    max_words = config['learning']['words_per_session']
    
    if len(all_words) > max_words:
        selected_words = random.sample(all_words, max_words)
    else:
        selected_words = all_words
    
    content = ""
    for i, (word, date) in enumerate(selected_words, 1):
        content += f"### {i}. {word['word']} (学习日期: {date})\n\n"
        content += f"**词义**: {word.get('definition', '请回忆词义')}\n\n"
        
        if word.get('example_sentences'):
            content += "**例句**:\n"
            for sentence in word['example_sentences']:
                content += f"- {sentence}\n"
        
        content += "\n---\n\n"
    
    return content

def format_sentences_review_section(all_sentences):
    """格式化句子复习部分"""
    if not all_sentences:
        return "暂无句子需要复习。"
    
    content = ""
    for i, (sentence, date) in enumerate(all_sentences, 1):
        content += f"### {i}. {sentence['sentence']} (学习日期: {date})\n\n"
        content += f"**翻译**: {sentence.get('translation', '请回忆翻译')}\n\n"
        content += f"**语境**: {sentence.get('context', '请回忆语境')}\n\n"
        content += "---\n\n"
    
    return content

def generate_quiz_section(all_words, all_sentences):
    """生成测试部分"""
    word_quiz = ""
    sentence_quiz = ""
    
    if all_words:
        # 随机选择5个单词进行测试
        quiz_words = random.sample(all_words, min(5, len(all_words)))
        word_quiz = "#### 单词填空\n\n"
        
        for i, (word, date) in enumerate(quiz_words, 1):
            # 创建填空题
            word_text = word['word']
            blanked = "_" * len(word_text)
            definition = word.get('definition', '词义')
            word_quiz += f"{i}. {definition} → {blanked}\n\n"
    
    if all_sentences:
        # 随机选择3个句子进行翻译测试
        quiz_sentences = random.sample(all_sentences, min(3, len(all_sentences)))
        sentence_quiz = "#### 句子翻译\n\n"
        
        for i, (sentence, date) in enumerate(quiz_sentences, 1):
            sentence_quiz += f"{i}. {sentence['sentence']}\n\n"
            sentence_quiz += "   翻译: _______________\n\n"
    
    return word_quiz, sentence_quiz

def generate_review(date_str=None):
    """生成复习资料"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 收集复习内容
    all_words, all_sentences = collect_review_content(date_str)
    
    # 加载模板
    template_path = Path(__file__).parent.parent / "templates" / "review_template.md"
    with open(template_path, 'r', encoding='utf-8') as f:
        template = f.read()
    
    # 格式化各个部分
    yesterday_content = format_yesterday_content(date_str)
    previous_content = format_previous_content(all_words, all_sentences)
    words_review_section = format_words_review_section(all_words)
    sentences_review_section = format_sentences_review_section(all_sentences)
    
    word_quiz, sentence_quiz = generate_quiz_section(all_words, all_sentences)
    
    # 替换模板变量
    content = template.format(
        date=date_str,
        yesterday_content=yesterday_content,
        previous_content=previous_content,
        words_review_section=words_review_section,
        sentences_review_section=sentences_review_section,
        word_quiz_section=word_quiz,
        sentence_quiz_section=sentence_quiz,
        total_words=len(all_words),
        total_sentences=len(all_sentences),
        review_days=len(get_review_dates(date_str))
    )
    
    # 确定输出路径
    config = load_config()
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    week_number = date_obj.isocalendar()[1]
    
    output_dir = Path(__file__).parent.parent / config['system']['output_path'] / f"week-{week_number:02d}"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / f"review_{date_str}.md"
    
    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"复习资料已生成: {output_file}")
    return output_file

if __name__ == "__main__":
    if len(sys.argv) > 1:
        date_str = sys.argv[1]
    else:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    generate_review(date_str)

