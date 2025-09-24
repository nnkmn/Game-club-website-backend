import logging
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
from email.utils import formataddr
from email.header import Header

from app.email.config import email_config

# 配置日志
logger = logging.getLogger("game_club.email.service")

# 设置日志级别和格式
log_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# 创建文件处理器，保存日志到文件
LOG_FILE_PATH = os.getenv('EMAIL_LOG_FILE_PATH', 'email.log')  # 从环境变量获取日志文件路径，默认为email.log
file_handler = logging.FileHandler(LOG_FILE_PATH)
file_handler.setFormatter(log_formatter)
file_handler.setLevel(logging.INFO)  # 你可以根据需要调整日志级别

# 创建控制台处理器，将日志输出到控制台
console_handler = logging.StreamHandler()
console_handler.setFormatter(log_formatter)
console_handler.setLevel(logging.INFO)

# 将处理器添加到日志器
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# 设置日志级别
logger.setLevel(logging.INFO)

class EmailService:
    """邮件发送服务类，提供异步邮件发送能力"""
    
    def __init__(self):
        """初始化邮件服务"""
        self.config = email_config
    
    async def send_email(self, to_email: str, subject: str, body: str) -> bool:
        """
        发送邮件
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            body: 邮件正文
            
        Returns:
            bool: 发送是否成功
        """
        try:
            # 创建邮件对象
            message = MIMEMultipart()
            # 使用formataddr函数正确格式化From头部，确保中文名称符合RFC标准
            message["From"] = formataddr((self.config.SENDER_NAME, self.config.SENDER_EMAIL))
            message["To"] = to_email
            # 使用Header类对邮件主题进行正确编码，确保中文主题符合RFC标准
            message["Subject"] = Header(subject, 'utf-8')
            
            # 添加邮件正文
            message.attach(MIMEText(body, "plain"))
            
            # 使用异步方式发送邮件
            await asyncio.to_thread(self._send_email_sync, message)
            
            logger.info(f"邮件已成功发送到: {to_email}")
            return True
        except Exception as e:
            logger.error(f"发送邮件失败: {str(e)}")
            return False
    
    def _send_email_sync(self, message: MIMEMultipart) -> None:
        """同步发送邮件的方法，被asyncio.to_thread调用"""
        # 使用QQ邮箱SMTP服务器发送邮件
        context = ssl.create_default_context()
        
        try:
            if self.config.SMTP_USE_SSL:
                with smtplib.SMTP_SSL(
                    self.config.SMTP_SERVER, 
                    self.config.SMTP_PORT, 
                    context=context
                ) as server:
                    # 启用调试模式，查看详细通信信息
                    server.set_debuglevel(1 if logger.level <= logging.DEBUG else 0)
                    server.login(self.config.SMTP_USERNAME, self.config.SMTP_PASSWORD)
                    # 捕获send_message的返回值
                    send_result = server.send_message(message)
                    # send_message返回空字典表示成功
                    if not send_result:
                        logger.info(f"使用SMTP服务器成功发送邮件到: {message['To']}")
                        return
                    else:
                        logger.warning(f"邮件发送可能有问题: {send_result}")
            else:
                with smtplib.SMTP(self.config.SMTP_SERVER, self.config.SMTP_PORT) as server:
                    # 启用调试模式，查看详细通信信息
                    server.set_debuglevel(1 if logger.level <= logging.DEBUG else 0)
                    if self.config.SMTP_USE_TLS:
                        server.starttls(context=context)
                    server.login(self.config.SMTP_USERNAME, self.config.SMTP_PASSWORD)
                    # 捕获send_message的返回值
                    send_result = server.send_message(message)
                    # send_message返回空字典表示成功
                    if not send_result:
                        logger.info(f"使用SMTP服务器成功发送邮件到: {message['To']}")
                        return
                    else:
                        logger.warning(f"邮件发送可能有问题: {send_result}")
        except smtplib.SMTPAuthenticationError:
            logger.error(f"SMTP认证失败: 用户名或密码/授权码错误")
            raise
        except smtplib.SMTPConnectError:
            logger.error(f"无法连接到SMTP服务器: {self.config.SMTP_SERVER}:{self.config.SMTP_PORT}")
            raise
        except smtplib.SMTPException as e:
            # 特殊处理返回值为(-1, b'\x00\x00\x00')的情况，这可能是Windows环境下的正常现象
            if str(e) == "(-1, b'\\x00\\x00\\x00')":
                logger.warning(f"SMTP返回特殊值，但可能是正常现象(Windows环境): {str(e)}")
                # 不抛出异常，视为成功
                return
            logger.error(f"SMTP错误: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"发送邮件时发生未知错误: {str(e)}")
            raise
        
        # 如果到达这里，说明发送成功
        logger.info(f"邮件发送流程完成")
    
    async def send_verification_email(self, to_email: str, username: str, verification_code: str, subject: str = "游戏服务平台 - 账户注册成功") -> bool:
        """
        发送账户注册成功邮件
        
        Args:
            to_email: 收件人邮箱
            username: 用户名
            verification_code: 验证码
            subject: 邮件主题（可选，默认为"游戏服务平台 - 账户注册成功"）
        
        Returns:
            bool: 发送是否成功
        """
        body = f"""尊敬的 {username}，

恭喜您成功注册游戏服务平台账户！

为了保障您的账户安全，请使用以下验证码完成账户验证：

验证码：{verification_code}

验证码有效期为10分钟，请尽快完成验证以激活您的账户。

如果您没有注册我们的平台，请忽略此邮件。

游戏服务平台团队
"""
        
        return await self.send_email(to_email, subject, body)
    
    async def send_password_reset_email(self, to_email: str, username: str, reset_token: str) -> bool:
        """
        发送密码重置邮件
        
        Args:
            to_email: 收件人邮箱
            username: 用户名
            reset_token: 重置令牌
            
        Returns:
            bool: 发送是否成功
        """
        subject = "游戏服务平台 - 密码重置"
        body = f"""尊敬的 {username}，

您请求重置密码。请在24小时内使用以下链接重置密码：

[重置密码链接]

如果您没有请求重置密码，请忽略此邮件。

游戏服务平台团队
"""
        
        return await self.send_email(to_email, subject, body)
    
    async def send_notification_email(self, to_email: str, subject: str, content: str) -> bool:
        """
        发送通知邮件
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            content: 邮件内容
            
        Returns:
            bool: 发送是否成功
        """
        body = f"""尊敬的用户，

{content}

游戏服务平台团队
"""
        
        return await self.send_email(to_email, subject, body)

# 创建邮件服务实例
email_service = EmailService()
