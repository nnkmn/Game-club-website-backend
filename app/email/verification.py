import random
import string
from datetime import datetime, timedelta
from typing import Optional
from app.database.sql import get_db, async_session
from app.database.modal import PlatformAccount
import logging

# 配置日志
logger = logging.getLogger("game_club.email.verification")

class EmailVerificationManager:
    """邮箱验证管理类，用于处理邮箱验证相关的逻辑"""
    
    @staticmethod
    async def generate_and_store_verification_code(db: async_session, user: PlatformAccount) -> str:
        """
        生成并存储邮箱验证码
        
        Args:
            db: 数据库会话对象
            user: 用户对象
        
        Returns:
            str: 生成的验证码
        """
        try:
            # 生成6位数字验证码
            verification_code = ''.join(random.choices(string.digits, k=6))
            
            # 存储验证码和过期时间（10分钟）
            user.verification_code = verification_code
            user.verification_expires = datetime.now() + timedelta(minutes=10)
            
            await db.commit()
            logger.info(f"验证码已存储: {user.email}")
            return verification_code
        except Exception as e:
            logger.error(f"存储验证码失败: {str(e)}")
            return ""
    
    @staticmethod
    async def verify_email(db: async_session, email: str, verification_code: str) -> bool:
        """
        验证邮箱和验证码
        
        Args:
            db: 数据库会话对象
            email: 用户邮箱
            verification_code: 验证码
        
        Returns:
            bool: 验证是否通过
        """
        try:
            # 查找用户
            from sqlmodel import select
            statement = select(PlatformAccount).where(PlatformAccount.email == email)
            result = await db.execute(statement)
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"用户不存在: {email}")
                return False
            
            # 检查验证码是否存在、是否匹配、是否过期
            if not user.verification_code or user.verification_code != verification_code:
                logger.warning(f"验证码不匹配: {email}")
                return False
            
            if not user.verification_expires or user.verification_expires < datetime.now():
                logger.warning(f"验证码已过期: {email}")
                return False
            
            # 验证通过，更新用户状态
            user.is_verified = True  # 使用已有的is_verified字段
            user.verification_code = None  # 清除验证码
            user.verification_expires = None  # 清除过期时间
            
            await db.commit()
            logger.info(f"邮箱验证成功: {email}")
            return True
        except Exception as e:
            logger.error(f"验证邮箱失败: {str(e)}")
            return False
    
    @staticmethod
    async def get_user_by_email(db: async_session, email: str) -> Optional[PlatformAccount]:
        """
        根据邮箱获取用户信息
        
        Args:
            db: 数据库会话对象
            email: 用户邮箱
        
        Returns:
            Optional[PlatformAccount]: 用户对象，不存在则返回None
        """
        try:
            from sqlmodel import select
            statement = select(PlatformAccount).where(PlatformAccount.email == email)
            result = await db.execute(statement)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"获取用户信息失败: {str(e)}")
            return None

# 创建验证管理器实例
verification_manager = EmailVerificationManager()