#!/usr/bin/env python3
"""
周总结生成脚本
汇总一周的学习内容并生成对话练习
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

def get_week_dates(week_number, year=None):
    """获取指定周的日期范围"""
    if year is None:
        year = datetime.now().year
    
    # 获取该年第一周的第一天
    jan_1 = datetime(year, 1, 1)
    first_monday = jan_1 + timedelta(days=(7 - jan_1.weekday()) % 7)
    
    # 计算指定周的开始日期
    week_start = first_monday + timedelta(weeks=week_number - 1)
    
    # 生成一周的日期
    week_dates = []
    for i in range(7):
        date = week_start + timedelta(days=i)
        week_dates.append(date.strftime("%Y-%m-%d"))
    
    return week_dates

def collect_week_content(week_number, year=None):
    """收集一周的学习内容"""
    week_dates = get_week_dates(week_number, year)
    
    all_words = []
    all_sentences = []
    study_days = 0
    
    for date_str in week_dates:
        data = load_daily_words(date_str)
        if data['words'] or data['sentences']:
            study_days += 1
            all_words.extend(data['words'])
            all_sentences.extend(data['sentences'])
    
    return all_words, all_sentences, study_days, week_dates

def format_weekly_words_section(words):
    """格式化本周重点单词"""
    if not words:
        return "本周没有学习新单词。"
    
    # 按频率或重要性排序（这里简单按字母顺序）
    sorted_words = sorted(words, key=lambda x: x['word'].lower())
    
    content = ""
    for i, word in enumerate(sorted_words, 1):
        content += f"### {i}. {word['word']}\n\n"
        content += f"**词义**: {word.get('definition', '待补充')}\n\n"
        content += f"**发音**: {word.get('pronunciation', '待补充')}\n\n"
        
        if word.get('example_sentences'):
            content += "**例句**:\n"
            for sentence in word['example_sentences']:
                content += f"- {sentence}\n"
        
        content += "\n---\n\n"
    
    return content

def format_weekly_sentences_section(sentences):
    """格式化本周重点句子"""
    if not sentences:
        return "本周没有学习新句子。"
    
    content = ""
    for i, sentence in enumerate(sentences, 1):
        content += f"### {i}. {sentence['sentence']}\n\n"
        content += f"**翻译**: {sentence.get('translation', '待补充')}\n\n"
        content += f"**语境**: {sentence.get('context', '待补充')}\n\n"
        content += "---\n\n"
    
    return content

def analyze_vocabulary_progress(words):
    """分析词汇掌握情况"""
    if not words:
        return "本周没有学习新词汇。"
    
    # 简单的分析
    total_words = len(words)
    
    # 按词汇类型分类（这里简化处理）
    word_types = {}
    for word in words:
        # 简单判断词性（实际应该用更复杂的方法）
        word_text = word['word'].lower()
        if word_text.endswith('ing'):
            word_types['动词/现在分词'] = word_types.get('动词/现在分词', 0) + 1
        elif word_text.endswith('ed'):
            word_types['动词/过去式'] = word_types.get('动词/过去式', 0) + 1
        elif word_text.endswith('ly'):
            word_types['副词'] = word_types.get('副词', 0) + 1
        else:
            word_types['其他'] = word_types.get('其他', 0) + 1
    
    content = f"本周共学习 {total_words} 个单词\n\n"
    content += "**词汇类型分布**:\n"
    for word_type, count in word_types.items():
        content += f"- {word_type}: {count} 个\n"
    
    return content

def analyze_grammar_progress(sentences):
    """分析语法理解情况"""
    if not sentences:
        return "本周没有学习新句子。"
    
    total_sentences = len(sentences)
    
    # 简单的句子长度分析
    short_sentences = sum(1 for s in sentences if len(s['sentence'].split()) <= 5)
    medium_sentences = sum(1 for s in sentences if 6 <= len(s['sentence'].split()) <= 10)
    long_sentences = sum(1 for s in sentences if len(s['sentence'].split()) > 10)
    
    content = f"本周共学习 {total_sentences} 个句子\n\n"
    content += "**句子复杂度分布**:\n"
    content += f"- 简单句(≤5词): {short_sentences} 个\n"
    content += f"- 中等句(6-10词): {medium_sentences} 个\n"
    content += f"- 复杂句(>10词): {long_sentences} 个\n"
    
    return content

def generate_conversation_practice(words, sentences):
    """生成对话练习"""
    if not words and not sentences:
        return "暂无内容生成对话练习。"
    
    # 选择一些单词和句子来创建对话
    selected_words = random.sample(words, min(5, len(words))) if words else []
    selected_sentences = random.sample(sentences, min(3, len(sentences))) if sentences else []
    
    conversation = """## 📞 实用对话练习

### 场景：日常交流

**A**: Hello! How are you doing today?

**B**: I'm doing well, thank you! I've been learning some new English words.

**A**: That's great! What kind of words have you been studying?

**B**: Well, I learned about """
    
    if selected_words:
        word_list = [word['word'] for word in selected_words[:3]]
        conversation += f"{', '.join(word_list[:-1])} and {word_list[-1]}."
    else:
        conversation += "various topics."
    
    conversation += """

**A**: Those sound useful! Can you use one of them in a sentence?

**B**: Sure! """
    
    if selected_sentences:
        conversation += selected_sentences[0]['sentence']
    else:
        conversation += "I'm still practicing with them."
    
    conversation += """

**A**: Excellent! Keep up the good work with your English learning.

**B**: Thank you! I will continue practicing every day.

### 练习要点

1. **发音练习**: 重点练习本周学习的单词发音
2. **语调练习**: 注意疑问句和陈述句的语调变化
3. **替换练习**: 尝试用其他本周学习的单词替换对话中的词汇
4. **角色扮演**: 与朋友或家人练习这段对话

### 扩展练习

尝试用本周学习的其他单词和句子创建类似的对话场景。"""
    
    return conversation

def generate_learning_suggestions(words, sentences, study_days):
    """生成学习建议"""
    suggestions = []
    
    if study_days < 5:
        suggestions.append("建议增加学习频率，每天至少收集1-2个新单词或句子")
    
    if len(words) < 10:
        suggestions.append("可以适当增加单词学习量，建议每周学习10-15个新单词")
    
    if len(sentences) < 5:
        suggestions.append("建议多收集实用句子，有助于提高语感和表达能力")
    
    suggestions.extend([
        "坚持每日复习，巩固已学内容",
        "尝试在日常对话中使用新学的单词和句子",
        "定期进行自测，检验学习效果",
        "可以通过看英文电影、听英文歌曲等方式增加语言输入"
    ])
    
    content = ""
    for i, suggestion in enumerate(suggestions, 1):
        content += f"{i}. {suggestion}\n"
    
    return content

def generate_weekly_summary(week_number=None, year=None):
    """生成周总结"""
    if week_number is None:
        # 获取当前周数
        now = datetime.now()
        week_number = now.isocalendar()[1]
        year = now.year
    
    if year is None:
        year = datetime.now().year
    
    # 收集一周的内容
    all_words, all_sentences, study_days, week_dates = collect_week_content(week_number, year)
    
    # 加载模板
    template_path = Path(__file__).parent.parent / "templates" / "weekly_summary_template.md"
    with open(template_path, 'r', encoding='utf-8') as f:
        template = f.read()
    
    # 格式化各个部分
    weekly_words_section = format_weekly_words_section(all_words)
    weekly_sentences_section = format_weekly_sentences_section(all_sentences)
    vocabulary_progress = analyze_vocabulary_progress(all_words)
    grammar_progress = analyze_grammar_progress(all_sentences)
    conversation_practice = generate_conversation_practice(all_words, all_sentences)
    learning_suggestions = generate_learning_suggestions(all_words, all_sentences, study_days)
    
    # 替换模板变量
    content = template.format(
        week_number=week_number,
        study_days=study_days,
        new_words_count=len(all_words),
        new_sentences_count=len(all_sentences),
        review_count=study_days,  # 简化处理
        weekly_words_section=weekly_words_section,
        weekly_sentences_section=weekly_sentences_section,
        vocabulary_progress=vocabulary_progress,
        grammar_progress=grammar_progress,
        conversation_practice=conversation_practice,
        learning_suggestions=learning_suggestions
    )
    
    # 确定输出路径
    config = load_config()
    output_dir = Path(__file__).parent.parent / config['system']['output_path'] / f"week-{week_number:02d}"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / f"weekly_summary_week-{week_number:02d}.md"
    
    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"周总结已生成: {output_file}")
    return output_file

if __name__ == "__main__":
    if len(sys.argv) > 1:
        week_number = int(sys.argv[1])
        year = int(sys.argv[2]) if len(sys.argv) > 2 else None
    else:
        week_number = None
        year = None
    
    generate_weekly_summary(week_number, year)

