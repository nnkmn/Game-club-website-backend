from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from contextlib import asynccontextmanager
import os
import logging
import smtplib
import ssl
import asyncio
from app.routers import platform_router, game_router, order_router, error_router, worker_router, admin_router
from app.database.sql import init_db
from app.routers.error import ErrorResponse
from app.email.config import email_config

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("game_club")

# 加载环境变量文件
load_dotenv()

# 确认环境变量是否加载成功
logger.info(f"加载环境变量：CORS_ORIGINS={os.getenv('CORS_ORIGINS')}")
logger.info("环境变量加载完成！")

# 从环境变量获取配置
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")

# 验证SMTP服务器配置
def verify_smtp_config():
    """验证SMTP服务器配置是否正确"""
    logger.info("开始验证SMTP服务器配置...")

    try:
        context = ssl.create_default_context()

        # 尝试连接SMTP服务器
        if email_config.SMTP_USE_SSL:
            with smtplib.SMTP_SSL(email_config.SMTP_SERVER, email_config.SMTP_PORT, context=context) as server:
                server.login(email_config.SMTP_USERNAME, email_config.SMTP_PASSWORD)
                logger.info(f"SMTP服务器连接成功: {email_config.SMTP_SERVER}:{email_config.SMTP_PORT} (SSL)")
        else:
            with smtplib.SMTP(email_config.SMTP_SERVER, email_config.SMTP_PORT) as server:
                if email_config.SMTP_USE_TLS:
                    server.starttls(context=context)
                    logger.info(f"SMTP服务器已启用SSL加密")
                server.login(email_config.SMTP_USERNAME, email_config.SMTP_PASSWORD)
                logger.info(f"SMTP服务器连接成功: {email_config.SMTP_SERVER}:{email_config.SMTP_PORT}")

        logger.info(f"发件人信息: {email_config.SENDER_NAME} <{email_config.SENDER_EMAIL}>")
        logger.info("SMTP服务器配置验证完成！")
        return True
    except smtplib.SMTPException as e:
        logger.error(f"SMTP服务器连接失败: {str(e)}")
    except Exception as e:
        logger.error(f"SMTP服务器配置验证失败: {str(e)}")
    
    logger.error("请注意：邮件发送功能可能无法正常工作！")
    return False

# 应用生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("开始初始化数据库...")
    try:
        await init_db()
        logger.info("数据库初始化完成！")
        
        # 验证外部SMTP配置（连接到配置的SMTP服务器）
        smtp_verified = await asyncio.to_thread(verify_smtp_config)
        if smtp_verified:
            logger.info("SMTP配置验证通过，邮件功能可以正常使用。")
        else:
            logger.warning("SMTP配置验证失败，邮件功能可能无法正常工作。")
        
        yield  # 应用运行中

    except Exception as e:
        logger.error(f"应用初始化失败: {str(e)}")
        raise e  # 如果初始化失败，抛出异常，停止应用

    finally:
        # 应用关闭时的清理操作
        logger.info("应用正在关闭...")
        # 这里可以添加数据库关闭、资源释放等清理工作


# FastAPI 应用实例
app = FastAPI(
    title="Game Club Backend API Server",
    description="游戏服务平台后端API，提供各类游戏服务等内容",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,       # 允许的来源列表，从环境变量读取
    allow_credentials=True,           # 允许携带 cookie 等凭据
    allow_methods=["*"],              # 允许所有 HTTP 方法
    allow_headers=["*"],              # 允许所有 headers
)

# 全局错误处理中间件
app.add_middleware(ErrorResponse)

# 注册路由
app.include_router(platform_router, prefix="/api/platform", tags=["Platform"])
app.include_router(game_router, prefix="/api/game", tags=["Game"])
app.include_router(order_router, prefix="/api/order", tags=["Order"])
app.include_router(error_router, prefix="/api/error", tags=["Error"])
app.include_router(worker_router, prefix="/api/worker", tags=["Worker"])
app.include_router(admin_router, prefix="/api/admin", tags=["Admin"])

# 根路由
@app.get("/")
async def root():
    return {
        "message": "Welcome to Game Club Backend API Server",
        "version": "0.1.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }
