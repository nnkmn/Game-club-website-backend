import jwt
import os
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta, timezone
import logging
import jwt

# 配置日志
logger = logging.getLogger("game_club_backend.jwt")

# 从环境变量获取JWT配置，如果没有则使用默认值
JWT_SECRET = os.getenv("JWT_SECRET", "default_secret_key")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", str(60 * 24 * 7)))  # 默认7天有效期

class JWTAuth:
    """JWT认证工具类，提供令牌创建和验证功能"""
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """创建JWT访问令牌"""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        try:
            token = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)  # type: ignore
            logger.info(f"Created JWT token for user_id: {data.get('user_id')}")
            return token
        except Exception as e:
            logger.error(f"Error creating JWT token: {str(e)}")
            raise

    @staticmethod
    def decode_token(token: str) -> List[Optional[Dict[str, Any]]]:
        """解码并验证JWT令牌"""
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])  # type: ignore
            logger.info(f"Successfully decoded JWT token for user_id: {payload.get('user_id')}")
            return [payload, None]
        except jwt.ExpiredSignatureError:
            logger.warning("JWT token has expired")
            return [None, {"error": "令牌已过期"}]
        except jwt.PyJWTError as e:
            logger.warning(f"Invalid JWT token: {str(e)}")
            return [None, {"error": "令牌无效"}]
        except Exception as e:
            logger.error(f"Unexpected error decoding JWT token: {str(e)}")
            return [None, {"error": "验证令牌时发生错误"}]
