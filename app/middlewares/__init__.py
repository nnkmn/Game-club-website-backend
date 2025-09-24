# 中间件模块初始化文件

from app.middlewares.jwt import JWTAuth
from app.middlewares.verification import require_role

__all__ = ["JWTAuth", "require_role"]