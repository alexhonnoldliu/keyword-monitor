import os
import sys
from datetime import datetime

# Add src directory to path for proper imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))

from scraper import KeywordScraper
from analyzer import KeywordAnalyzer
from notifier import EmailNotifier

def main():
    print(f"""
    ╔════════════════════════════════════════╗
    ║     🔍 关键词监控系统 v1.0              ║
    ║     运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}     ║
    ╚════════════════════════════════════════╝
    """)
    
    # 1. 抓取关键词
    scraper = KeywordScraper()
    keywords = scraper.scrape_all()
    
    # 2. 分析关键词
    analyzer = KeywordAnalyzer()
    counter = analyzer.count_frequency(keywords)
    
    # 获取 TOP 5 最高频关键词
    top_5_keywords = counter.most_common(5)
    
    # 3. 输出结果
    print("\n📊 今日热门关键词 TOP 20:")
    print("-" * 40)
    for i, (keyword, count) in enumerate(counter.most_common(20), 1):
        print(f"{i:2d}. {keyword:<20s} {count:4d} 次")
    
    # 4. 获取邮件配置
    print("\n" + "="*60)
    print("📧 邮件配置检查:")
    sender_email = os.environ.get('SENDER_EMAIL')
    sender_password = os.environ.get('SENDER_PASSWORD')
    receiver_email = os.environ.get('RECEIVER_EMAIL')
    
    print(f"  SENDER_EMAIL: {'✓ 已配置' if sender_email else '✗ 未配置'}")
    print(f"  SENDER_PASSWORD: {'✓ 已配置' if sender_password else '✗ 未配置'}")
    print(f"  RECEIVER_EMAIL: {'✓ 已配置' if receiver_email else '✗ 未配置'}")
    print(f"  所有配置完整: {'✓ 是' if all([sender_email, sender_password, receiver_email]) else '✗ 否'}")
    print("="*60)
    
    # 5. 发送邮件：无论是否有异常，都发送 TOP 5 关键词
    if top_5_keywords:
        if all([sender_email, sender_password, receiver_email]):
            print(f"\n📨 开始发送日报邮件到 {receiver_email}...")
            notifier = EmailNotifier(sender_email, sender_password, receiver_email)
            result = notifier.send_daily_report(top_5_keywords, counter.most_common(20))
            if result:
                print("✅ 日报邮件发送成功！")
            else:
                print("❌ 邮件发送失败，请查看上方错误信息")
        else:
            print("\n⚠️  邮件配置不完整，跳过邮件通知")
            print("请在 GitHub Secrets 中设置: SENDER_EMAIL, SENDER_PASSWORD, RECEIVER_EMAIL")
    else:
        print("\n⚠️  未获取到关键词，无法发送日报")
    
    print(f"\n{'='*60}")
    print("监控任务完成！")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
