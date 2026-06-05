我来帮你写一个完整的自动监控系统，可以在 GitHub Actions 上每天自动运行。

## 项目结构

```
keyword-monitor/
├── .github/
│   └── workflows/
│       └── monitor.yml
├── src/
│   ├── __init__.py
│   ├── scraper.py
│   ├── analyzer.py
│   ├── notifier.py
│   └── main.py
├── requirements.txt
└── README.md
```

## 1. GitHub Actions 配置文件

**.github/workflows/monitor.yml**
```yaml
name: Daily Keyword Monitor

on:
  schedule:
    # 每天北京时间7点运行 (UTC+8 = UTC 23:00 前一天)
    - cron: '0 23 * * *'
  workflow_dispatch:  # 允许手动触发

jobs:
  monitor:
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Setup Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    
    - name: Install Chrome
      run: |
        sudo apt-get update
        sudo apt-get install -y wget gnupg
        wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
        sudo sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list'
        sudo apt-get update
        sudo apt-get install -y google-chrome-stable
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run monitor
      env:
        SENDER_EMAIL: ${{ secrets.SENDER_EMAIL }}
        SENDER_PASSWORD: ${{ secrets.SENDER_PASSWORD }}
        RECEIVER_EMAIL: ${{ secrets.RECEIVER_EMAIL }}
      run: python src/main.py
```

## 2. 核心爬虫模块

**src/scraper.py**
```python
import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class KeywordScraper:
    def __init__(self):
        self.keywords = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_github_trending(self):
        """抓取 GitHub Trending"""
        try:
            url = "https://github.com/trending"
            response = requests.get(url, headers=self.headers, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            repos = soup.select('article.Box-row')
            for repo in repos[:20]:
                h2 = repo.find('h2')
                if h2:
                    text = h2.get_text(strip=True).replace('\n', '').replace(' ', '')
                    self.keywords.extend(re.findall(r'[a-zA-Z0-9_-]+', text))
            
            print(f"✓ GitHub: 抓取完成")
        except Exception as e:
            print(f"✗ GitHub 抓取失败: {e}")
    
    def scrape_bilibili_hot(self):
        """抓取 B站 热门"""
        try:
            url = "https://api.bilibili.com/x/web-interface/popular?ps=50&pn=1"
            headers = {
                **self.headers,
                'Referer': 'https://www.bilibili.com',
            }
            response = requests.get(url, headers=headers, timeout=15)
            data = response.json()
            
            for item in data.get('data', {}).get('list', []):
                title = item.get('title', '')
                self.keywords.extend(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', title))
            
            print(f"✓ B站: 抓取完成")
        except Exception as e:
            print(f"✗ B站抓取失败: {e}")
    
    def scrape_douyin_hot(self):
        """抓取 抖音 热门"""
        try:
            # 使用第三方API获取抖音热搜
            url = "https://www.iesdouyin.com/web/api/v2/hotsearch/billboard/word/"
            headers = {
                **self.headers,
                'Referer': 'https://www.douyin.com',
            }
            response = requests.get(url, headers=headers, timeout=15)
            data = response.json()
            
            for item in data.get('word_list', []):
                word = item.get('word', '')
                self.keywords.append(word)
            
            print(f"✓ 抖音: 抓取完成")
        except Exception as e:
            print(f"✗ 抖音抓取失败: {e}")
    
    def scrape_kuaishou_hot(self):
        """抓取 快手 热门"""
        try:
            url = "https://www.kuaishou.com/?isHome=1"
            response = requests.get(url, headers=self.headers, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取热门标签
            hot_tags = soup.find_all('span', class_='tag-text')
            for tag in hot_tags[:20]:
                self.keywords.append(tag.get_text(strip=True))
            
            print(f"✓ 快手: 抓取完成")
        except Exception as e:
            print(f"✗ 快手抓取失败: {e}")
    
    def scrape_tech_news(self):
        """抓取科技新闻网站"""
        tech_sources = [
            {
                'name': '36kr',
                'url': 'https://www.36kr.com/hot-list/catalog',
                'parser': self.parse_36kr
            },
            {
                'name': 'InfoQ',
                'url': 'https://www.infoq.cn/public/v1/article/recommend',
                'parser': self.parse_infoq
            },
            {
                'name': 'ITHOME',
                'url': 'https://www.ithome.com/',
                'parser': self.parse_ithome
            }
        ]
        
        for source in tech_sources:
            try:
                source['parser'](source['url'])
                print(f"✓ {source['name']}: 抓取完成")
            except Exception as e:
                print(f"✗ {source['name']} 抓取失败: {e}")
    
    def parse_36kr(self, url):
        """解析 36氪"""
        headers = {**self.headers, 'Referer': 'https://www.36kr.com'}
        response = requests.get(url, headers=headers, timeout=15)
        data = response.json()
        
        for item in data.get('data', {}).get('items', [])[:30]:
            title = item.get('title', '') or item.get('template_material', {}).get('title', '')
            self.keywords.extend(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', title))
    
    def parse_infoq(self, url):
        """解析 InfoQ"""
        response = requests.get(url, headers=self.headers, timeout=15)
        data = response.json()
        
        for item in data.get('data', [])[:20]:
            title = item.get('article_title', '')
            self.keywords.extend(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', title))
    
    def parse_ithome(self, url):
        """解析 IT之家"""
        response = requests.get(url, headers=self.headers, timeout=15)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        news_items = soup.select('.new-list li')[:30]
        for item in news_items:
            title_elem = item.select_one('.title a')
            if title_elem:
                title = title_elem.get_text(strip=True)
                self.keywords.extend(re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', title))
    
    def scrape_all(self):
        """执行所有抓取任务"""
        print(f"\n{'='*50}")
        print(f"开始抓取 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*50}\n")
        
        self.keywords = []
        
        # 并行抓取所有源
        sources = [
            self.scrape_github_trending,
            self.scrape_bilibili_hot,
            self.scrape_douyin_hot,
            self.scrape_kuaishou_hot,
            self.scrape_tech_news
        ]
        
        for source in sources:
            source()
            time.sleep(2)  # 避免请求过快
        
        print(f"\n{'='*50}")
        print(f"抓取完成，共获取 {len(self.keywords)} 个关键词")
        print(f"{'='*50}\n")
        
        return self.keywords
```

## 3. 分析模块

**src/analyzer.py**
```python
from collections import Counter
import json
import os
from datetime import datetime, timedelta
import numpy as np

class KeywordAnalyzer:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.history_file = os.path.join(data_dir, "keyword_history.json")
        self.load_history()
    
    def load_history(self):
        """加载历史数据"""
        if os.path.exists(self.history_file):
            with open(self.history_file, 'r', encoding='utf-8') as f:
                self.history = json.load(f)
        else:
            self.history = {}
    
    def save_history(self):
        """保存历史数据"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def count_frequency(self, keywords):
        """统计关键词频率"""
        # 过滤短词和无意义词
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', 
                      '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你',
                      'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
                      'github', 'com', 'http', 'https', 'www'}
        
        filtered_keywords = [
            word for word in keywords 
            if len(word) >= 2 and word.lower() not in stop_words
        ]
        
        # 统计频率
        counter = Counter(filtered_keywords)
        
        # 保存今日数据
        today = datetime.now().strftime('%Y-%m-%d')
        self.history[today] = dict(counter.most_common(100))  # 保存前100个
        self.save_history()
        
        return counter
    
    def detect_anomalies(self, current_counter, threshold_percentile=95):
        """检测异常升高的关键词"""
        anomalies = []
        
        # 获取过去7天的数据（不包括今天）
        today = datetime.now().strftime('%Y-%m-%d')
        past_dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                     for i in range(1, 8)]
        
        # 计算历史平均值和标准差
        for keyword, count in current_counter.most_common(50):  # 检查前50个高频词
            history_counts = []
            for date in past_dates:
                if date in self.history and keyword in self.history[date]:
                    history_counts.append(self.history[date][keyword])
            
            if len(history_counts) >= 3:  # 至少有3天历史数据
                mean = np.mean(history_counts)
                std = np.std(history_counts)
                
                # Z-score方法检测异常
                if std > 0:
                    z_score = (count - mean) / std
                    if z_score > 2.5:  # 超过2.5个标准差视为异常
                        anomalies.append({
                            'keyword': keyword,
                            'count': count,
                            'mean': round(mean, 2),
                            'z_score': round(z_score, 2),
                            'increase': round(((count - mean) / mean) * 100, 1)
                        })
        
        # 按z_score排序
        anomalies.sort(key=lambda x: x['z_score'], reverse=True)
        
        return anomalies[:10]  # 返回前10个异常关键词
```

## 4. 邮件通知模块

**src/notifier.py**
```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

class EmailNotifier:
    def __init__(self, sender_email, sender_password, receiver_email):
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.receiver_email = receiver_email
        
        # 邮件服务器配置（以QQ邮箱为例）
        self.smtp_server = "smtp.qq.com"
        self.smtp_port = 465
    
    def send_alert(self, anomalies, top_keywords):
        """发送异常提醒邮件"""
        if not anomalies:
            return False
        
        # 创建邮件
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'🚨 关键词异常监控警报 - {datetime.now().strftime("%Y-%m-%d %H:%M")}'
        msg['From'] = self.sender_email
        msg['To'] = self.receiver_email
        
        # 创建HTML邮件内容
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                           color: white; padding: 20px; border-radius: 10px; }}
                .alert-box {{ background: #fff3cd; border-left: 4px solid #ffc107; 
                              padding: 15px; margin: 10px 0; border-radius: 5px; }}
                .keyword {{ color: #dc3545; font-weight: bold; font-size: 18px; }}
                .stats {{ display: inline-block; padding: 2px 8px; background: #f8f9fa; 
                          border-radius: 3px; margin: 2px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th {{ background: #667eea; color: white; padding: 12px; text-align: left; }}
                td {{ padding: 10px; border-bottom: 1px solid #dee2e6; }}
                .footer {{ margin-top: 30px; padding: 20px; background: #f8f9fa; 
                           border-radius: 10px; text-align: center; color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🔍 关键词异常监控报告</h1>
                <p>监控时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            </div>
            
            <div class="alert-box">
                <h3>⚠️ 发现 {len(anomalies)} 个异常升高的关键词</h3>
                <p style="color: #856404;">
                    以下关键词的关注度在过去24小时内出现异常增长，建议关注相关动态。
                </p>
            </div>
            
            <h2>📊 异常关键词详情</h2>
            <table>
                <tr>
                    <th>关键词</th>
                    <th>当前频率</th>
                    <th>历史均值</th>
                    <th>增长幅度</th>
                    <th>异常指数</th>
                </tr>
        """
        
        for anomaly in anomalies:
            increase_arrow = "↑" if anomaly['increase'] > 0 else "↓"
            html_content += f"""
                <tr>
                    <td><span class="keyword">{anomaly['keyword']}</span></td>
                    <td>{anomaly['count']}</td>
                    <td>{anomaly['mean']}</td>
                    <td style="color: {'red' if anomaly['increase'] > 0 else 'green'};">
                        {increase_arrow} {abs(anomaly['increase'])}%
                    </td>
                    <td>{anomaly['z_score']}</td>
                </tr>
            """
        
        html_content += """
            </table>
            
            <h2>🔥 今日热门关键词 TOP10</h2>
            <div>
        """
        
        for keyword, count in top_keywords[:10]:
            html_content += f'<span class="stats">{keyword}: {count}次</span> '
        
        html_content += f"""
            </div>
            
            <div class="footer">
                <p>🤖 此邮件由关键词监控系统自动发送</p>
                <p>监控范围：GitHub · B站 · 抖音 · 快手 · 36氪 · IT之家 · InfoQ</p>
                <p>下次监控时间：明天 07:00</p>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_content, 'html', 'utf-8'))
        
        try:
            # 发送邮件
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, self.receiver_email, msg.as_string())
            
            print(f"✓ 异常告警邮件已发送到 {self.receiver_email}")
            return True
        except Exception as e:
            print(f"✗ 邮件发送失败: {e}")
            return False
```

## 5. 主程序

**src/main.py**
```python
import os
import sys
from datetime import datetime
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
    anomalies = analyzer.detect_anomalies(counter)
    
    # 3. 输出结果
    print("\n📊 今日热门关键词 TOP 20:")
    print("-" * 40)
    for i, (keyword, count) in enumerate(counter.most_common(20), 1):
        print(f"{i:2d}. {keyword:<20s} {count:4d} 次")
    
    if anomalies:
        print(f"\n⚠️  发现 {len(anomalies)} 个异常关键词:")
        print("-" * 60)
        for a in anomalies:
            print(f"• {a['keyword']}: 当前{a['count']}次 (历史均值{a['mean']}, 增长{a['increase']}%)")
        
        # 4. 发送邮件通知
        sender_email = os.environ.get('SENDER_EMAIL')
        sender_password = os.environ.get('SENDER_PASSWORD')
        receiver_email = os.environ.get('RECEIVER_EMAIL')
        
        if all([sender_email, sender_password, receiver_email]):
            notifier = EmailNotifier(sender_email, sender_password, receiver_email)
            notifier.send_alert(anomalies, counter.most_common(10))
        else:
            print("\n⚠️  邮件配置不完整，跳过邮件通知")
            print("请在 GitHub Secrets 中设置: SENDER_EMAIL, SENDER_PASSWORD, RECEIVER_EMAIL")
    else:
        print("\n✅ 未发现异常关键词，无需发送告警")
    
    print(f"\n{'='*60}")
    print("监控任务完成！")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
```

## 6. 依赖文件

**requirements.txt**
```
requests==2.31.0
beautifulsoup4==4.12.2
selenium==4.15.0
lxml==4.9.3
numpy==1.24.3
```

## 使用说明

### 1. 创建 GitHub 仓库
```bash
mkdir keyword-monitor
cd keyword-monitor
# 将上述文件放入相应目录
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/你的用户名/keyword-monitor.git
git push -u origin main
```

### 2. 配置 GitHub Secrets
在 GitHub 仓库中设置：
1. 进入 Settings → Secrets and variables → Actions
2. 添加以下 secrets：
   - `SENDER_EMAIL`: 发件邮箱地址
   - `SENDER_PASSWORD`: 邮箱授权码（QQ邮箱需要开启SMTP服务获取）
   - `RECEIVER_EMAIL`: 接收告警的邮箱

### 3. 获取邮箱授权码
QQ邮箱示例：
1. 登录QQ邮箱 → 设置 → 账户
2. 开启 POP3/SMTP 服务
3. 获取授权码

### 4. 测试运行
在 GitHub Actions 页面手动触发 workflow 测试。

## 功能特点

1. ✅ 自动每日运行（北京时间7:00）
2. ✅ 多平台关键词采集
3. ✅ 关键词频率统计
4. ✅ 异常检测（Z-score算法）
5. ✅ 邮件告警通知
6. ✅ 历史数据存储
7. ✅ 美观的HTML报告

这个系统会自动监控各大平台的热门关键词，当发现某个关键词关注度异常升高时会立即通过邮件通知你。
