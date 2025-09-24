from fastapi import Request, HTTPException, status
from functools import wraps
import logging
from typing import Callable, Any, Optional, TypeVar
from fastapi import Request, HTTPException, status
from app.database.sql import async_session, get_entity_by_id
from app.database.modal import PlatformAccount, UserRole
from app.middlewares.jwt import JWTAuth

# 配置日志记录器
logger = logging.getLogger("game_club.verification")

# 定义类型变量，用于保持被装饰函数的类型提示
F = TypeVar('F', bound=Callable[..., Any])

def require_role(min_role: UserRole) -> Callable:
    """角色权限验证装饰器或依赖项，确保用户具有指定的最低角色权限才能访问路由"""
    # 作为依赖项使用时的逻辑
    async def role_checker(request: Request):
        # 直接使用传入的request对象
        if request is None:
            logger.error("Failed to get request object in permission check")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="未能获取到请求对象"
            )
        
        # 提取并验证JWT令牌
        token = request.headers.get("Authorization")
        if not token or not token.startswith("Bearer "):
            logger.warning(f"Missing or invalid Authorization header: {token}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="未提供有效的JWT令牌"
            )
        
        token = token[7:]  # 移除"Bearer "前缀
        payload, error = JWTAuth.decode_token(token)
        
        if error or not payload:
            error_msg = error["error"] if error else "JWT无效"
            logger.warning(f"Invalid JWT token: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail=error_msg
            )
        
        # 获取用户ID并验证用户存在性
        user_id = payload.get("user_id")
        if not user_id:
            logger.warning("JWT token missing user_id")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="JWT令牌缺少用户ID"
            )
        
        # 创建临时数据库会话以验证用户
        async with async_session() as db:
            user = await get_entity_by_id(db, PlatformAccount, user_id)
            if not user:
                logger.warning(f"User not found: {user_id}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, 
                    detail="用户不存在"
                )
        
        # 角色优先级映射（用于比较权限）
        role_priority = {
            UserRole.USER: 1,
            UserRole.WORKER: 2,
            UserRole.ADMIN: 3
        }
        
        # 将字符串类型的用户角色转换为UserRole枚举类型
        try:
            user_role_enum = UserRole(user.role)
        except ValueError:
            logger.warning(f"无效的用户角色: {user.role}")
            # 默认设置为最低权限角色
            user_role_enum = UserRole.USER
        
        # 验证角色优先级映射中的键是否存在
        user_role_value = role_priority.get(user_role_enum, 1)
        min_role_value = role_priority.get(min_role, 3)
        
        # 使用映射值进行权限比较
        if user_role_value < min_role_value:
            logger.warning(f"Insufficient permissions: user {user_id} has role {user_role_enum.name}, requires {min_role.name}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="权限不足"
            )
        
        return user
    
    # 作为装饰器使用时的逻辑
    def decorator(func: F) -> F:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # 尝试从参数中获取request对象
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            if request is None:
                request = kwargs.get("request")
                     
            if request is None:
                logger.error("Failed to get request object in permission check")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail="未能获取到请求对象"
                )
            
            # 调用上面定义的role_checker进行权限验证
            await role_checker(request)
            
            # 执行原始函数
            return await func(*args, **kwargs)
        
        return wrapper  # type: ignore
    
    # 根据使用方式返回不同的对象
    # 当使用@require_role()时，返回decorator
    # 当使用Depends(require_role())时，role_checker会被直接调用
    return decorator