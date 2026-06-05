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
