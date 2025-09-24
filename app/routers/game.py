from fastapi import APIRouter, Depends, HTTPException, Query, Request
from app.database.sql import create_entity, get_entity_by_id, update_entity, get_db, delete_entity
from app.database.modal import GameAccount, PlatformAccount, DeviceType, PlatformType, UserRole, Order, OrderStatus
from app.middlewares.verification import require_role
from sqlmodel import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, root_validator
from typing import Optional, Union
import logging
from datetime import datetime
import re
import os

logger = logging.getLogger("game_account_router")

DEVICE_MAPPING = {1: DeviceType.MOBILE, 2: DeviceType.PC}
PLATFORM_MAPPING = {1: PlatformType.WECHAT, 2: PlatformType.QQ, 3: PlatformType.STEAM}

router = APIRouter()

# ---------------------- Pydantic 模型 ----------------------
class BindRequest(BaseModel):
    user_id: int
    nickname: str
    uid: Union[str, int]
    device: int
    platform: int

    @root_validator(pre=True)
    def validate_uid_device_platform(cls, values):
        uid = str(values.get("uid", ""))
        if len(uid) < 6 or len(uid) > 50:
            raise ValueError("uid length must be 6-50 characters")
        values["uid"] = uid

        device = values.get("device")
        if device not in DEVICE_MAPPING:
            raise ValueError(f"Invalid device type: {device}")
        values["device"] = DEVICE_MAPPING[device]

        platform = values.get("platform")
        if platform not in PLATFORM_MAPPING:
            raise ValueError(f"Invalid platform type: {platform}")
        values["platform"] = PLATFORM_MAPPING[platform]

        return values

class UnbindRequest(BaseModel):
    user_id: int
    game_account_id: int

class UpdateGameAccountRequest(BaseModel):
    user_id: int
    game_account_id: int
    nickname: Optional[str] = None
    device: Optional[DeviceType] = None
    remark: Optional[str] = None

# ---------------------- 工具函数 ----------------------
# 注意：游戏账户绑定当前不需要验证码验证
def validate_game_nickname(nickname: str) -> bool:
    pattern = r"^[a-zA-Z0-9_\u4e00-\u9fa5]{2,50}$"
    return bool(re.match(pattern, nickname))

# ---------------------- 接口 ----------------------

@router.post("/bind")
@require_role(UserRole.USER)
async def bind_account(request: Request, data: BindRequest, db: AsyncSession = Depends(get_db)):
    user = await get_entity_by_id(db, PlatformAccount, data.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 根据platform的实际类型进行适当处理，并转换为大写
    platform_value = data.platform.value if hasattr(data.platform, 'value') else data.platform
    platform_value_upper = platform_value.upper()  # 转换为大写
    stmt = select(GameAccount).where(GameAccount.game_uid == data.uid, GameAccount.platform_type == platform_value_upper)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="该游戏账户已被绑定")

    if not validate_game_nickname(data.nickname):
        raise HTTPException(status_code=400, detail="昵称格式不正确")

    # 检查并获取枚举值的value属性，转换为大写后写入数据库
    device_value = data.device.value if hasattr(data.device, 'value') else data.device
    platform_value = data.platform.value if hasattr(data.platform, 'value') else data.platform
    
    # 转换为大写形式
    device_value_upper = device_value.upper()
    platform_value_upper = platform_value.upper()
    
    game_account = GameAccount(
        platform_account_id=data.user_id,
        game_name=data.nickname,
        game_uid=data.uid,
        device_type=device_value_upper,  # 存储大写值
        platform_type=platform_value_upper,  # 存储大写值
        created_at=datetime.now(),
        updated_at=datetime.now()
    )

    try:
        # 直接使用依赖注入的数据库会话，无需手动开启事务
        await create_entity(db, game_account)

        return {
            "msg": "游戏账户绑定成功",
            "user_id": data.user_id,
            "game_account_id": game_account.id,
            "uid": game_account.game_uid,
            "platform": game_account.platform_type.name.lower()
        }
    except Exception as e:
        logger.error(f"绑定游戏账户失败: {e}")
        raise HTTPException(status_code=500, detail="服务器内部错误")

@router.post("/unbind")
@require_role(UserRole.ADMIN)
async def unbind_account(data: UnbindRequest, db: AsyncSession = Depends(get_db)):
    user = await get_entity_by_id(db, PlatformAccount, data.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    game_account = await get_entity_by_id(db, GameAccount, data.game_account_id)
    if not game_account:
        raise HTTPException(status_code=404, detail="游戏账户不存在")

    if game_account.platform_account_id != data.user_id:
        raise HTTPException(status_code=403, detail="无权限解绑该游戏账户")

    try:
        async with db.begin():
            await delete_entity(db, GameAccount, data.game_account_id)
        return {"msg": "解绑成功", "user_id": data.user_id, "game_account_id": data.game_account_id}
    except Exception as e:
        logger.error(f"解绑游戏账户失败: {e}")
        raise HTTPException(status_code=500, detail="解绑游戏账户失败")

@router.post("/self-unbind")
@require_role(UserRole.USER)
async def self_unbind_account(data: UnbindRequest, db: AsyncSession = Depends(get_db)):
    user = await get_entity_by_id(db, PlatformAccount, data.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    game_account = await get_entity_by_id(db, GameAccount, data.game_account_id)
    if not game_account:
        raise HTTPException(status_code=404, detail="游戏账户不存在")
    if game_account.platform_account_id != data.user_id:
        raise HTTPException(status_code=403, detail="无权限解绑该游戏账户")

    stmt = select(Order).where(
        Order.game_account_id == data.game_account_id,
        or_(
            Order.status == OrderStatus.PENDING_PAYMENT,
            Order.status == OrderStatus.PAID,
            Order.status == OrderStatus.IN_PROGRESS
        )
    )
    result = await db.execute(stmt)
    if result.scalars().all():
        raise HTTPException(status_code=400, detail="该游戏账户有进行中的订单，无法解绑")

    try:
        async with db.begin():
            await delete_entity(db, GameAccount, data.game_account_id)
        return {"msg": "游戏账户解绑成功", "user_id": data.user_id, "game_account_id": data.game_account_id}
    except Exception as e:
        logger.error(f"用户自助解绑失败: {e}")
        raise HTTPException(status_code=500, detail="解绑游戏账户失败")

@router.post("/update")
@require_role(UserRole.USER)
async def update_game_account(data: UpdateGameAccountRequest, db: AsyncSession = Depends(get_db)):
    game_account = await get_entity_by_id(db, GameAccount, data.game_account_id)
    if not game_account:
        raise HTTPException(status_code=404, detail="游戏账户不存在")
    if game_account.platform_account_id != data.user_id:
        raise HTTPException(status_code=403, detail="无权限更新该游戏账户")

    update_fields = {}
    if data.nickname:
        if not validate_game_nickname(data.nickname):
            raise HTTPException(status_code=400, detail="昵称格式不正确")
        update_fields["game_name"] = data.nickname
    if data.device:
        update_fields["device_type"] = data.device
    if data.remark:
        update_fields["remark"] = data.remark
    update_fields["updated_at"] = datetime.now()

    try:
        async with db.begin():
            await update_entity(db, GameAccount, data.game_account_id, **update_fields)

        return {
            "msg": "游戏账户信息更新成功",
            "user_id": data.user_id,
            "game_account_id": data.game_account_id,
            "updated_fields": list(update_fields.keys())
        }
    except Exception as e:
        logger.error(f"更新游戏账户失败: {e}")
        raise HTTPException(status_code=500, detail="更新游戏账户信息失败")

@router.get("/info")
@require_role(UserRole.USER)
async def get_account_info(
    user_id: int = Query(...),
    platform: Optional[PlatformType] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    user = await get_entity_by_id(db, PlatformAccount, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    stmt = select(GameAccount).where(GameAccount.platform_account_id == user_id)
    if platform:
        stmt = stmt.where(GameAccount.platform_type == platform)
    result = await db.execute(stmt)
    accounts = result.scalars().all()

    return {
        "accounts": [
            {
                "id": a.id,
                "nickname": a.game_name,
                "uid": a.game_uid,
                "device": a.device_type.name.lower(),
                "platform": a.platform_type.name.lower(),
                "created_at": a.created_at.isoformat() if a.created_at else None,
                "updated_at": a.updated_at.isoformat() if a.updated_at else None,
                "remark": getattr(a, "remark", None)
            } for a in accounts
        ],
        "total_count": len(accounts),
        "user_id": user_id,
        "platform": platform.name.lower() if platform else None
    }

@router.get("/detail")
@require_role(UserRole.USER)
async def get_account_detail(game_account_id: int = Query(...), db: AsyncSession = Depends(get_db)):
    game_account = await get_entity_by_id(db, GameAccount, game_account_id)
    if not game_account:
        raise HTTPException(status_code=404, detail="游戏账户不存在")

    current_user_id = game_account.platform_account_id
    if game_account.platform_account_id != current_user_id:
        raise HTTPException(status_code=403, detail="无权限查看该游戏账户")

    return {
        "account": {
            "id": game_account.id,
            "nickname": game_account.game_name,
            "uid": game_account.game_uid,
            "device": game_account.device_type.name.lower(),
            "platform": game_account.platform_type.name.lower(),
            "belongs_to": game_account.platform_account_id,
            "created_at": game_account.created_at.isoformat() if game_account.created_at else None,
            "updated_at": game_account.updated_at.isoformat() if game_account.updated_at else None,
            "remark": getattr(game_account, "remark", None)
        },
        "msg": "获取游戏账户详细信息成功"
    }
