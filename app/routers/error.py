from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import logging
import traceback
from typing import Dict, Any, Optional
from enum import Enum

# 配置日志记录器
logger = logging.getLogger("game_club.errors")

router = APIRouter()

# 错误码枚举类
class ErrorCode(Enum):
    # 系统级错误 (1000-1999)
    SYSTEM_ERROR = (1000, "系统内部错误")
    DATABASE_ERROR = (1001, "数据库操作错误")
    NETWORK_ERROR = (1002, "网络连接错误")
    SERVICE_UNAVAILABLE = (1003, "服务暂时不可用")
    
    # 认证授权错误 (2000-2999)
    UNAUTHORIZED = (2000, "未授权访问")
    INVALID_TOKEN = (2001, "无效的令牌")
    EXPIRED_TOKEN = (2002, "令牌已过期")
    PERMISSION_DENIED = (2003, "权限不足")
    ACCOUNT_LOCKED = (2004, "账户已锁定")
    
    # 用户相关错误 (3000-3999)
    USER_NOT_FOUND = (3000, "用户不存在")
    USER_ALREADY_EXISTS = (3001, "用户已存在")
    INVALID_CREDENTIALS = (3002, "用户名或密码错误")
    INVALID_EMAIL = (3003, "无效的邮箱地址")
    EMAIL_ALREADY_USED = (3004, "邮箱已被使用")
    
    # 订单相关错误 (4000-4999)
    ORDER_NOT_FOUND = (4000, "订单不存在")
    INVALID_ORDER_STATUS = (4001, "无效的订单状态")
    ORDER_CREATION_FAILED = (4002, "创建订单失败")
    ORDER_UPDATE_FAILED = (4003, "更新订单失败")
    CANNOT_CANCEL_ORDER = (4004, "无法取消该订单")
    
    # 游戏相关错误 (5000-5999)
    GAME_NOT_SUPPORTED = (5000, "不支持的游戏")
    GAME_ACCOUNT_NOT_FOUND = (5001, "游戏账户不存在")
    GAME_ACCOUNT_ALREADY_BOUND = (5002, "游戏账户已绑定")
    INVALID_GAME_ACCOUNT = (5003, "无效的游戏账户")
    BINDING_FAILED = (5004, "绑定失败")
    
    # 验证错误 (6000-6999)
    VALIDATION_ERROR = (6000, "请求参数验证失败")
    MISSING_PARAMETERS = (6001, "缺少必要参数")
    INVALID_PARAMETERS = (6002, "无效的参数值")
    CAPTCHA_ERROR = (6003, "验证码错误或已过期")
    
    # 支付相关错误 (7000-7999)
    PAYMENT_FAILED = (7000, "支付失败")
    INVALID_PAYMENT_METHOD = (7001, "无效的支付方式")
    PAYMENT_AMOUNT_MISMATCH = (7002, "支付金额不匹配")
    TRANSACTION_FAILED = (7003, "交易处理失败")
    
    # 打手相关错误 (8000-8999)
    WORKER_NOT_FOUND = (8000, "打手不存在")
    WORKER_BUSY = (8001, "打手忙碌中")
    APPLICATION_PENDING = (8002, "申请正在处理中")
    APPLICATION_REJECTED = (8003, "申请已被拒绝")
    CANNOT_ACCEPT_ORDER = (8004, "无法接受该订单")
    
    # 其他错误 (9000-9999)
    UNKNOWN_ERROR = (9999, "未知错误")

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message

# 统一错误响应模型
class ErrorResponse(BaseHTTPMiddleware):
    """\全局错误处理中间件"""
    async def dispatch(self, request: Request, call_next):
        try:
            # 尝试执行请求
            response = await call_next(request)
            return response
        except HTTPException as exc:
            # 处理HTTP异常
            error_code = getattr(exc, "error_code", ErrorCode.SYSTEM_ERROR.code)
            error_message = exc.detail if exc.detail else ErrorCode.SYSTEM_ERROR.message
            
            logger.warning(f"HTTP异常 - 状态码: {exc.status_code}, 错误码: {error_code}, 消息: {error_message}, 路径: {request.url.path}")
            
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "error": True,
                    "code": error_code,
                    "message": error_message,
                    "data": None,
                    "path": request.url.path
                }
            )
        except RequestValidationError as exc:
            # 处理请求验证错误
            logger.warning(f"请求验证错误 - 路径: {request.url.path}, 错误: {str(exc)}")
            
            # 提取验证错误的详细信息
            validation_errors = []
            for error in exc.errors():
                field = ".".join(str(loc) for loc in error["loc"])
                validation_errors.append({
                    "field": field,
                    "message": error["msg"],
                    "type": error["type"]
                })
            
            return JSONResponse(
                status_code=422,
                content={
                    "error": True,
                    "code": ErrorCode.VALIDATION_ERROR.code,
                    "message": ErrorCode.VALIDATION_ERROR.message,
                    "data": {
                        "validation_errors": validation_errors
                    },
                    "path": request.url.path
                }
            )
        except Exception as exc:
            # 处理未捕获的异常
            error_traceback = traceback.format_exc()
            logger.error(f"未捕获异常 - 路径: {request.url.path}, 错误: {str(exc)}\n{error_traceback}")
            
            # 检查是否是数据库相关错误
            db_errors = ["database", "sql", "psycopg2", "sqlite"]
            is_db_error = any(error in str(exc).lower() for error in db_errors)
            
            error_code = ErrorCode.DATABASE_ERROR.code if is_db_error else ErrorCode.SYSTEM_ERROR.code
            error_message = ErrorCode.DATABASE_ERROR.message if is_db_error else ErrorCode.SYSTEM_ERROR.message
            
            return JSONResponse(
                status_code=500,
                content={
                    "error": True,
                    "code": error_code,
                    "message": error_message,
                    "data": None,
                    "path": request.url.path
                }
            )

# 创建自定义HTTP异常，支持错误码
class CustomHTTPException(HTTPException):
    """自定义HTTP异常，支持错误码"""
    def __init__(self, status_code: int, error_code: ErrorCode, detail: Optional[str] = None):
        self.error_code = error_code.code
        message = detail if detail else error_code.message
        super().__init__(status_code=status_code, detail=message)

# 错误码信息接口
@router.get("/codes")
async def get_error_codes():
    """
    获取所有错误码信息
    返回系统中定义的所有错误码及其描述
    """
    try:
        logger.info("请求获取所有错误码信息")
        
        # 按错误类型分类错误码
        error_categories = {
            "system": [],
            "auth": [],
            "user": [],
            "order": [],
            "game": [],
            "validation": [],
            "payment": [],
            "worker": [],
            "other": []
        }
        
        # 分类错误码
        for error in ErrorCode:
            if 1000 <= error.code < 2000:
                error_categories["system"].append({"code": error.code, "message": error.message})
            elif 2000 <= error.code < 3000:
                error_categories["auth"].append({"code": error.code, "message": error.message})
            elif 3000 <= error.code < 4000:
                error_categories["user"].append({"code": error.code, "message": error.message})
            elif 4000 <= error.code < 5000:
                error_categories["order"].append({"code": error.code, "message": error.message})
            elif 5000 <= error.code < 6000:
                error_categories["game"].append({"code": error.code, "message": error.message})
            elif 6000 <= error.code < 7000:
                error_categories["validation"].append({"code": error.code, "message": error.message})
            elif 7000 <= error.code < 8000:
                error_categories["payment"].append({"code": error.code, "message": error.message})
            elif 8000 <= error.code < 9000:
                error_categories["worker"].append({"code": error.code, "message": error.message})
            else:
                error_categories["other"].append({"code": error.code, "message": error.message})
        
        # 移除空的分类
        non_empty_categories = {k: v for k, v in error_categories.items() if v}
        
        logger.info(f"成功返回 {len(ErrorCode)} 个错误码信息")
        return {
            "error": False,
            "total": len(ErrorCode),
            "categories": non_empty_categories
        }
        
    except Exception as e:
        logger.error(f"获取错误码信息时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail="获取错误码信息失败")

# 健康检查接口
@router.get("/health")
async def health_check():
    """
    服务健康检查接口
    用于监控服务运行状态
    """
    try:
        logger.debug("健康检查请求")
        return {
            "status": "healthy",
            "timestamp": "2024-01-01T00:00:00Z",
            "version": "0.1.0"
        }
    except Exception as e:
        logger.error(f"健康检查失败: {str(e)}")
        raise HTTPException(status_code=500, detail="服务不健康")
