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
