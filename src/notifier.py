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
    
    def send_daily_report(self, top_5_keywords, all_keywords):
        """发送每日热门关键词报告"""
        if not top_5_keywords:
            return False
        
        # 创建邮件
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'🔥 每日热门关键词TOP5 - {datetime.now().strftime("%Y-%m-%d")}'
        msg['From'] = self.sender_email
        msg['To'] = self.receiver_email
        
        # 创建HTML邮件内容
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; margin: 0; padding: 0; background: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px 20px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 28px; font-weight: bold; }}
                .header p {{ margin: 10px 0 0 0; font-size: 14px; opacity: 0.9; }}
                .content {{ padding: 30px 20px; }}
                .top5-container {{ display: flex; flex-direction: column; gap: 15px; margin: 20px 0; }}
                .keyword-card {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 20px;
                    border-radius: 8px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                }}
                .keyword-card .rank {{ font-size: 32px; font-weight: bold; margin-right: 20px; opacity: 0.8; }}
                .keyword-card .keyword-info {{ flex: 1; }}
                .keyword-card .keyword-name {{ font-size: 20px; font-weight: bold; margin-bottom: 5px; }}
                .keyword-card .keyword-count {{ font-size: 14px; opacity: 0.9; }}
                .section-title {{ font-size: 18px; font-weight: bold; color: #333; margin: 25px 0 15px 0; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
                .stats-table {{ width: 100%; border-collapse: collapse; }}
                .stats-table td {{ padding: 8px; border-bottom: 1px solid #eee; }}
                .stats-table .rank {{ color: #667eea; font-weight: bold; text-align: center; width: 40px; }}
                .stats-table .keyword {{ font-weight: bold; }}
                .footer {{ background: #f8f9fa; padding: 20px; text-align: center; color: #6c757d; font-size: 12px; border-top: 1px solid #eee; }}
                .time-info {{ color: #999; font-size: 12px; margin-top: 10px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔥 每日热门关键词 TOP 5</h1>
                    <p>监控时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
                </div>
                
                <div class="content">
                    <p style="font-size: 16px; color: #333; margin: 0 0 20px 0;">
                        今天网络热门关键词排行出炉，以下是出现频次最高的 5 个关键词 ⬇️
                    </p>
                    
                    <div class="top5-container">
        """
        
        # 为 TOP 5 添加彩色卡片
        colors = [
            ('255, 193, 7', '#FFD54F'),   # 金色
            ('244, 67, 54', '#EF9A9A'),   # 红色
            ('33, 150, 243', '#90CAF9'),  # 蓝色
            ('76, 175, 80', '#A5D6A7'),   # 绿色
            ('156, 39, 176', '#CE93D8'),  # 紫色
        ]
        
        for i, (keyword, count) in enumerate(top_5_keywords[:5]):
            rank = i + 1
            html_content += f"""
                        <div class="keyword-card" style="background: linear-gradient(135deg, rgb({colors[i][0]}) 0%, rgba({colors[i][0]}, 0.8) 100%);">
                            <div class="rank"># {rank}</div>
                            <div class="keyword-info">
                                <div class="keyword-name">{keyword}</div>
                                <div class="keyword-count">出现频次：<strong>{count}</strong> 次</div>
                            </div>
                        </div>
            """
        
        html_content += """
                    </div>
                    
                    <div class="section-title">📊 全天关键词排行 TOP 20</div>
                    <table class="stats-table">
                        <tr style="background: #f8f9fa;">
                            <td class="rank">排名</td>
                            <td class="keyword">关键词</td>
                            <td style="text-align: right; width: 80px;">频次</td>
                        </tr>
        """
        
        for i, (keyword, count) in enumerate(all_keywords[:20]):
            html_content += f"""
                        <tr>
                            <td class="rank">{i+1}</td>
                            <td class="keyword">{keyword}</td>
                            <td style="text-align: right;">{count}</td>
                        </tr>
            """
        
        html_content += f"""
                    </table>
                </div>
                
                <div class="footer">
                    <p style="margin: 0;">🤖 此邮件由关键词监控系统自动发送</p>
                    <p style="margin: 5px 0 0 0;">监控范围：GitHub · B站 · 抖音 · 快手 · 36氪 · IT之家 · InfoQ</p>
                    <p class="time-info">下次监控时间：{(datetime.now().replace(hour=7, minute=0, second=0, microsecond=0) + __import__('datetime').timedelta(days=1)).strftime("%Y-%m-%d 07:00")}</p>
                </div>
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
            
            print(f"✓ 日报邮件已发送到 {self.receiver_email}")
            return True
        except Exception as e:
            print(f"✗ 邮件发送失败: {e}")
            return False
    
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
