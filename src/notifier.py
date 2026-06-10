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
            print("❌ 没有关键词数据")
            return False
        
        # 创建邮件
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'🔥 每日热门关键词TOP5 - {datetime.now().strftime("%Y-%m-%d")}'
        msg['From'] = self.sender_email
        msg['To'] = self.receiver_email
        
        # 简化的HTML邮件内容
        html_content = f"""
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }}
                .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 10px; padding: 20px; }}
                .header {{ background: #667eea; color: white; padding: 20px; text-align: center; border-radius: 5px; }}
                h1 {{ margin: 0; font-size: 24px; }}
                .content {{ padding: 20px 0; }}
                .keyword-item {{ background: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #667eea; border-radius: 3px; }}
                .keyword-name {{ font-size: 18px; font-weight: bold; color: #333; }}
                .keyword-count {{ font-size: 14px; color: #666; margin-top: 5px; }}
                .footer {{ text-align: center; color: #999; font-size: 12px; margin-top: 30px; border-top: 1px solid #eee; padding-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔥 每日热门关键词 TOP 5</h1>
                    <p>{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
                </div>
                
                <div class="content">
                    <h2 style="color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px;">最热关键词</h2>
        """
        
        # 添加 TOP 5
        for i, (keyword, count) in enumerate(top_5_keywords[:5], 1):
            html_content += f"""
                    <div class="keyword-item">
                        <div class="keyword-name">#{i} {keyword}</div>
                        <div class="keyword-count">出现频次：{count} 次</div>
                    </div>
            """
        
        html_content += """
                    <h2 style="color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; margin-top: 30px;">完整排行 TOP 20</h2>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr style="background: #667eea; color: white;">
                            <td style="padding: 10px; text-align: center;">排名</td>
                            <td style="padding: 10px;">关键词</td>
                            <td style="padding: 10px; text-align: right;">频次</td>
                        </tr>
        """
        
        for i, (keyword, count) in enumerate(all_keywords[:20], 1):
            bg_color = "#f9f9f9" if i % 2 == 0 else "white"
            html_content += f"""
                        <tr style="background: {bg_color};">
                            <td style="padding: 10px; text-align: center; border-bottom: 1px solid #eee;">{i}</td>
                            <td style="padding: 10px; border-bottom: 1px solid #eee;">{keyword}</td>
                            <td style="padding: 10px; text-align: right; border-bottom: 1px solid #eee;">{count}</td>
                        </tr>
            """
        
        html_content += f"""
                    </table>
                    
                    <div class="footer">
                        <p>🤖 此邮件由关键词监控系统自动生成</p>
                        <p>监控范围：GitHub · B站 · 抖音 · 快手 · 36氪 · IT之家 · InfoQ</p>
                        <p>📧 发件人：{self.sender_email}</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_content, 'html', 'utf-8'))
        
        try:
            print(f"📧 正在连接到 {self.smtp_server}:{self.smtp_port}...")
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port, timeout=10) as server:
                print("✓ 已连接到 SMTP 服务器")
                print(f"📝 正在登录 {self.sender_email}...")
                server.login(self.sender_email, self.sender_password)
                print("✓ 登录成功")
                print(f"📨 正在发送邮件到 {self.receiver_email}...")
                server.sendmail(self.sender_email, self.receiver_email, msg.as_string())
                print("✓ 邮件已成功发送")
            
            print(f"✓ 日报邮件已发送到 {self.receiver_email}")
            return True
        except smtplib.SMTPAuthenticationError as e:
            error_msg = f"✗ SMTP 认证失败（邮箱或密码错误）: {e}"
            print(error_msg)
            return False
        except smtplib.SMTPException as e:
            error_msg = f"✗ SMTP 错误: {e}"
            print(error_msg)
            return False
        except Exception as e:
            error_msg = f"✗ 邮件发送失败: {type(e).__name__}: {e}"
            print(error_msg)
            return False
    
    def send_alert(self, anomalies, top_keywords):
        """发送异常提醒邮件"""
        if not anomalies:
            return False
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'🚨 关键词异常监控警报 - {datetime.now().strftime("%Y-%m-%d %H:%M")}'
        msg['From'] = self.sender_email
        msg['To'] = self.receiver_email
        
        html_content = f"""
        <html>
        <head>
            <meta charset="UTF-8">
        </head>
        <body>
            <h2>关键词异常监控报告</h2>
            <p>发现 {len(anomalies)} 个异常关键词</p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(html_content, 'html', 'utf-8'))
        
        try:
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, self.receiver_email, msg.as_string())
            print(f"✓ 异常告警邮件已发送到 {self.receiver_email}")
            return True
        except Exception as e:
            print(f"✗ 邮件发送失败: {e}")
            return False
