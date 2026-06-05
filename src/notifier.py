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
