# 路由模块初始化文件

from app.routers.platform import router as platform_router
from app.routers.game import router as game_router
from app.routers.order import router as order_router
from app.routers.error import router as error_router
from app.routers.worker import router as worker_router
from app.routers.admin import router as admin_router

__all__ = [
    "platform_router",
    "game_router",
    "order_router",
    "error_router",
    "worker_router",
    "admin_router"
]