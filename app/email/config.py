import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class EmailConfig:
    """邮件配置类，用于存储SMTP服务的配置信息"""
    # SMTP服务器配置
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.example.com")  # SMTP服务器地址
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))  # SMTP服务器端口
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "your-email@example.com")  # 用户名/发信地址
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "your-password-or-app-key")  # 密码/授权码
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "True").lower() == "true"  # 是否使用TLS加密
    SMTP_USE_SSL = os.getenv("SMTP_USE_SSL", "False").lower() == "true"  # 是否使用SSL加密
    
    # 邮件发送者信息
    SENDER_NAME = os.getenv("SENDER_NAME", "Your Organization Name")  # 显示名称
    SENDER_EMAIL = os.getenv("SENDER_EMAIL", "your-email@example.com")  # 发件人邮箱

# 创建配置实例
email_config = EmailConfig()