# 数据库模块初始化文件

from app.database.sql import engine, async_session, init_db, create_entity, get_entity_by_id, get_entities, update_entity, delete_entity
from app.database.modal import (
    SQLModel,
    PlatformAccount,
    GameAccount,
    Order,
    UserRole,
    DeviceType,
    PlatformType,
    OrderType,
    OrderStatus
)

# 导出常用组件
export_models = {
    "PlatformAccount": PlatformAccount,
    "GameAccount": GameAccount,
    "Order": Order
}

# 导出枚举类型
export_enums = {
    "UserRole": UserRole,
    "DeviceType": DeviceType,
    "PlatformType": PlatformType,
    "OrderType": OrderType,
    "OrderStatus": OrderStatus
}