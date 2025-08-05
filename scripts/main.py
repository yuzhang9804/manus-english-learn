#!/usr/bin/env python3
"""
英语学习系统主控制脚本
"""

import sys
import os
from datetime import datetime
from pathlib import Path

# 添加脚本目录到Python路径
sys.path.append(str(Path(__file__).parent))

from collect_words import collect_words
from generate_daily_study import generate_daily_study
from generate_review import generate_review
from generate_weekly_summary import generate_weekly_summary

def show_help():
    """显示帮助信息"""
    help_text = """
英语学习系统 - 使用说明

命令格式:
  python main.py <command> [arguments]

可用命令:
  collect <text>              - 收集单词或句子
  daily [date]               - 生成每日学习资料 (格式: YYYY-MM-DD)
  review [date]              - 生成复习资料 (格式: YYYY-MM-DD)
  weekly [week_number] [year] - 生成周总结 (例: 5 2025)
  auto-daily                 - 自动生成今日学习和复习资料
  auto-weekly                - 自动生成本周总结
  help                       - 显示此帮助信息

示例:
  python main.py collect "hello world"
  python main.py daily 2025-02-05
  python main.py review
  python main.py weekly 5 2025
  python main.py auto-daily
"""
    print(help_text)

def auto_daily():
    """自动生成每日学习和复习资料"""
    today = datetime.now().strftime("%Y-%m-%d")
    
    print(f"正在生成 {today} 的学习资料...")
    
    try:
        # 生成每日学习资料
        daily_file = generate_daily_study(today)
        print(f"✓ 每日学习资料: {daily_file}")
        
        # 生成复习资料
        review_file = generate_review(today)
        print(f"✓ 复习资料: {review_file}")
        
        # 提交到Git
        commit_to_git(f"Add daily materials for {today}")
        
        print("✓ 每日资料生成完成！")
        
    except Exception as e:
        print(f"✗ 生成失败: {e}")

def auto_weekly():
    """自动生成周总结"""
    now = datetime.now()
    week_number = now.isocalendar()[1]
    year = now.year
    
    print(f"正在生成第 {week_number} 周的总结...")
    
    try:
        # 生成周总结
        summary_file = generate_weekly_summary(week_number, year)
        print(f"✓ 周总结: {summary_file}")
        
        # 提交到Git
        commit_to_git(f"Add weekly summary for week {week_number}")
        
        print("✓ 周总结生成完成！")
        
    except Exception as e:
        print(f"✗ 生成失败: {e}")

def commit_to_git(message):
    """提交更改到Git"""
    try:
        import subprocess
        
        # 切换到项目根目录
        project_root = Path(__file__).parent.parent
        os.chdir(project_root)
        
        # Git操作
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-m", message], check=True)
        subprocess.run(["git", "push"], check=True)
        
        print("✓ 已提交到GitHub")
        
    except subprocess.CalledProcessError as e:
        print(f"Git操作失败: {e}")
    except Exception as e:
        print(f"提交失败: {e}")

def main():
    """主函数"""
    if len(sys.argv) < 2:
        show_help()
        return
    
    command = sys.argv[1].lower()
    
    try:
        if command == "collect":
            if len(sys.argv) < 3:
                print("错误: 请提供要收集的文本")
                return
            
            text = sys.argv[2]
            result = collect_words(text)
            print(f"已收集 {result['words_count']} 个单词，{result['sentences_count']} 个句子")
            print("已收到")
            
        elif command == "daily":
            date_str = sys.argv[2] if len(sys.argv) > 2 else None
            generate_daily_study(date_str)
            
        elif command == "review":
            date_str = sys.argv[2] if len(sys.argv) > 2 else None
            generate_review(date_str)
            
        elif command == "weekly":
            week_number = int(sys.argv[2]) if len(sys.argv) > 2 else None
            year = int(sys.argv[3]) if len(sys.argv) > 3 else None
            generate_weekly_summary(week_number, year)
            
        elif command == "auto-daily":
            auto_daily()
            
        elif command == "auto-weekly":
            auto_weekly()
            
        elif command == "help":
            show_help()
            
        else:
            print(f"未知命令: {command}")
            show_help()
            
    except Exception as e:
        print(f"执行失败: {e}")

if __name__ == "__main__":
    main()

