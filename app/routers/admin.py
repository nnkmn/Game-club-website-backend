from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import secrets

from fastapi import APIRouter, Depends, Query, Request, HTTPException, status as http_status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select, func

from app.database.sql import (
    async_session,
    get_entity_by_id,
    update_entity,
    delete_entity,
    create_entity,
    execute_query
)
from app.database.modal import (
    Order,
    PlatformAccount,
    UserRole,
    OrderStatus,
    WorkerApplication,
    PaymentTransaction,
    InvitationCode
)
from app.middlewares.verification import require_role

import logging

# 配置日志记录器
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
router = APIRouter(tags=["Admin"])

# 数据库会话依赖项
async def get_db():
    """提供数据库会话的依赖项"""
    async with async_session() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"数据库会话出错: {str(e)}")
            raise
        finally:
            await session.close()

# =============================================================================
# 订单管理模块
# =============================================================================
class OrderFilterRequest(BaseModel):
    status: Optional[OrderStatus] = None
    type: Optional[str] = None
    game_account_id: Optional[int] = None
    created_by: Optional[int] = None

@router.get("/order/list")
@require_role(UserRole.ADMIN)
async def list_orders(
    request: Request,
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(10, description="每页数量", ge=1, le=100),
    status: Optional[OrderStatus] = Query(None, description="订单状态过滤"),
    type: Optional[str] = Query(None, description="订单类型过滤"),
    start_time: Optional[datetime] = Query(None, description="开始时间"),
    end_time: Optional[datetime] = Query(None, description="结束时间"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取订单列表（管理员）
    支持分页、状态过滤、类型过滤和时间范围过滤
    """
    try:
        logger.info(f"管理员请求订单列表，页码: {page}，每页数量: {page_size}")
        
        # 构建查询语句
        stmt = select(Order)
        
        # 添加过滤条件
        if status:
            stmt = stmt.where(Order.status == status)
            logger.info(f"添加订单状态过滤: {status}")
        if type:
            stmt = stmt.where(Order.type == type)
            logger.info(f"添加订单类型过滤: {type}")
        if start_time:
            stmt = stmt.where(Order.created_at >= start_time)
            logger.info(f"添加开始时间过滤: {start_time}")
        if end_time:
            stmt = stmt.where(Order.created_at <= end_time)
            logger.info(f"添加结束时间过滤: {end_time}")
        
        # 排序
        stmt = stmt.order_by(Order.created_at.desc())
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        orders = result.scalars().all()
        
        # 查询总条数
        count_stmt = select(func.count()).select_from(Order)
        if status: count_stmt = count_stmt.where(Order.status == status)
        if type: count_stmt = count_stmt.where(Order.type == type)
        if start_time: count_stmt = count_stmt.where(Order.created_at >= start_time)
        if end_time: count_stmt = count_stmt.where(Order.created_at <= end_time)
        count_result = await db.execute(count_stmt)
        total = count_result.scalar_one()
        
        # 格式化返回结果
        orders_list = [
            {
                "id": o.id,
                "status": o.status,
                "type": o.type,
                "sub_type": o.sub_type,
                "game_account_id": o.game_account_id,
                "created_by": o.created_by,
                "price": o.price,
                "created_at": o.created_at,
                "updated_at": o.updated_at,
                "worker_id": o.worker_id,
                "payment_method": o.payment_method,
                "transaction_id": o.transaction_id
            }
            for o in orders
        ]
        
        logger.info(f"成功获取订单列表，共 {total} 条记录")
        return {
            "orders": orders_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"获取订单列表时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单列表失败: {str(e)}")

class UpdateOrderStatusRequest(BaseModel):
    order_id: int = Field(..., description="订单ID")
    status: OrderStatus = Field(..., description="新订单状态")
    reason: Optional[str] = Field(None, description="状态变更原因", max_length=200)

@router.post("/order/status")
@require_role(UserRole.ADMIN)
async def update_order_status(
    request: Request,
    data: UpdateOrderStatusRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    更新订单状态（管理员）
    验证订单存在性并更新状态
    """
    try:
        logger.info(f"管理员尝试更新订单状态，订单ID: {data.order_id}，新状态: {data.status}")
        
        # 验证订单存在性
        order = await get_entity_by_id(db, Order, data.order_id)
        if not order:
            logger.warning(f"订单不存在: {data.order_id}")
            raise HTTPException(status_code=404, detail="订单不存在")
            
        # 记录状态变更前的信息
        old_status = order.status
        
        # 事务处理，更新订单状态
        try:
            await db.begin()
            await update_entity(
                db, 
                Order, 
                data.order_id, 
                status=data.status,
                updated_at=datetime.now()
            )
            
            # 如果有变更原因，记录日志
            if data.reason:
                logger.info(f"订单 {data.order_id} 状态从 {old_status} 变更为 {data.status}，原因: {data.reason}")
            else:
                logger.info(f"订单 {data.order_id} 状态从 {old_status} 变更为 {data.status}")
            
            await db.commit()
        except Exception as e:
            await db.rollback()
            logger.error(f"更新订单状态时发生错误: {str(e)}")
            raise HTTPException(status_code=500, detail="更新订单状态失败，数据库操作错误")
            
        return {"msg": "订单状态已更新", "order_id": data.order_id, "old_status": old_status, "new_status": data.status}
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"更新订单状态时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新订单状态失败: {str(e)}")

@router.get("/order/detail")
@require_role(UserRole.ADMIN)
async def get_order_detail(
    request: Request,
    order_id: int = Query(..., description="订单ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取订单详情（管理员）
    获取包含所有关联信息的订单详细数据
    """
    try:
        logger.info(f"管理员请求订单详情，订单ID: {order_id}")
        
        # 获取订单基本信息
        order = await get_entity_by_id(db, Order, order_id)
        if not order:
            logger.warning(f"订单不存在: {order_id}")
            raise HTTPException(status_code=404, detail="订单不存在")
            
        # 获取关联的用户信息
        user = await get_entity_by_id(db, PlatformAccount, order.created_by)
        user_info = None
        if user:
            user_info = {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "created_at": user.created_at
            }
            
        # 获取关联的交易记录
        transaction_stmt = select(PaymentTransaction).where(PaymentTransaction.order_id == order_id)
        transaction_result = await db.execute(transaction_stmt)
        transactions = transaction_result.scalars().all()
        transaction_list = [
            {
                "id": t.id,
                "amount": t.amount,
                "payment_method": t.payment_method,
                "transaction_id": t.transaction_id,
                "status": t.status,
                "created_at": t.created_at
            }
            for t in transactions
        ]
        
        # 构建完整的订单详情
        order_detail = {
            "id": order.id,
            "status": order.status,
            "type": order.type,
            "sub_type": order.sub_type,
            "game_account_id": order.game_account_id,
            "created_by": order.created_by,
            "worker_id": order.worker_id,
            "price": order.price,
            "special_request": order.special_request,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "payment_method": order.payment_method,
            "transaction_id": order.transaction_id,
            "cancel_reason": order.cancel_reason,
            "user_info": user_info,
            "transactions": transaction_list
        }
        
        logger.info(f"成功获取订单 {order_id} 的详细信息")
        return {"order": order_detail}
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"获取订单详情时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单详情失败: {str(e)}")

@router.get("/order/logs")
@require_role(UserRole.ADMIN)
async def order_logs(
    request: Request,
    order_id: Optional[int] = Query(None, description="订单ID"),
    start_time: Optional[datetime] = Query(None, description="开始时间"),
    end_time: Optional[datetime] = Query(None, description="结束时间"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取订单操作日志（管理员）
    获取订单相关的操作历史记录
    """
    try:
        logger.info(f"管理员请求订单日志，订单ID: {order_id}")
        
        # 注意：实际应用中，应该有专门的日志表来存储操作记录
        # 这里仅作为示例，返回模拟数据
        
        # 模拟日志数据
        mock_logs = [
            {
                "id": 1,
                "order_id": order_id or 1,
                "action": "CREATE",
                "actor": "user",
                "actor_id": 1,
                "details": "创建订单",
                "created_at": datetime.now() - timedelta(hours=2)
            },
            {
                "id": 2,
                "order_id": order_id or 1,
                "action": "PAYMENT",
                "actor": "system",
                "actor_id": None,
                "details": "订单支付成功",
                "created_at": datetime.now() - timedelta(hours=1)
            },
            {
                "id": 3,
                "order_id": order_id or 1,
                "action": "STATUS_UPDATE",
                "actor": "admin",
                "actor_id": 999,
                "details": "订单状态更新为进行中",
                "created_at": datetime.now() - timedelta(minutes=30)
            }
        ]
        
        # 根据参数过滤日志
        filtered_logs = mock_logs
        if order_id:
            filtered_logs = [log for log in filtered_logs if log["order_id"] == order_id]
        if start_time:
            filtered_logs = [log for log in filtered_logs if log["created_at"] >= start_time]
        if end_time:
            filtered_logs = [log for log in filtered_logs if log["created_at"] <= end_time]
        
        # 按时间降序排序
        filtered_logs.sort(key=lambda x: x["created_at"], reverse=True)
        
        logger.info(f"成功获取订单日志，共 {len(filtered_logs)} 条记录")
        return {"logs": filtered_logs}
        
    except Exception as e:
        logger.error(f"获取订单日志时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单日志失败: {str(e)}")

# =============================================================================
# 用户与权限管理模块
# =============================================================================
class UpdatePermissionRequest(BaseModel):
    user_id: int = Field(..., description="用户ID")
    role: UserRole = Field(..., description="新角色")
    reason: Optional[str] = Field(None, description="权限变更原因", max_length=200)

@router.get("/user/list")
@require_role(UserRole.ADMIN)
async def list_users(
    request: Request,
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(10, description="每页数量", ge=1, le=100),
    role: Optional[UserRole] = Query(None, description="角色过滤"),
    username: Optional[str] = Query(None, description="用户名搜索"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户列表（管理员）
    支持分页、角色过滤和用户名搜索
    """
    try:
        logger.info(f"管理员请求用户列表，页码: {page}，每页数量: {page_size}")
        
        # 构建查询语句
        stmt = select(PlatformAccount)
        
        # 添加过滤条件
        if role:
            stmt = stmt.where(PlatformAccount.role == role)
            logger.info(f"添加角色过滤: {role}")
        if username:
            stmt = stmt.where(PlatformAccount.username.contains(username))
            logger.info(f"添加用户名搜索: {username}")
        
        # 排序
        stmt = stmt.order_by(PlatformAccount.created_at.desc())
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        users = result.scalars().all()
        
        # 查询总条数
        count_stmt = select(func.count()).select_from(PlatformAccount)
        if role: count_stmt = count_stmt.where(PlatformAccount.role == role)
        if username: count_stmt = count_stmt.where(PlatformAccount.username.contains(username))
        count_result = await db.execute(count_stmt)
        total = count_result.scalar_one()
        
        # 格式化返回结果
        users_list = [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "role": u.role,
                "created_at": u.created_at,
                "last_login": u.last_login
            }
            for u in users
        ]
        
        logger.info(f"成功获取用户列表，共 {total} 条记录")
        return {
            "users": users_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"获取用户列表时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取用户列表失败: {str(e)}")

@router.get("/user/detail")
@require_role(UserRole.ADMIN)
async def get_user_detail(
    request: Request,
    user_id: int = Query(..., description="用户ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户详情（管理员）
    获取用户的详细信息和相关数据
    """
    try:
        logger.info(f"管理员请求用户详情，用户ID: {user_id}")
        
        # 获取用户基本信息
        user = await get_entity_by_id(db, PlatformAccount, user_id)
        if not user:
            logger.warning(f"用户不存在: {user_id}")
            raise HTTPException(status_code=404, detail="用户不存在")
            
        # 查询该用户的订单数量（按状态统计）
        order_status_query = """
            SELECT status, COUNT(*) as count
            FROM orders
            WHERE created_by = :user_id
            GROUP BY status
        """
        order_stats = await execute_query(db, order_status_query, {"user_id": user_id})
        
        # 构建用户详情
        user_detail = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at,
            "last_login": user.last_login,
            "order_stats": [
                {"status": row["status"], "count": row["count"]}
                for row in order_stats
            ]
        }
        
        logger.info(f"成功获取用户 {user_id} 的详细信息")
        return {"user": user_detail}
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"获取用户详情时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取用户详情失败: {str(e)}")

@router.post("/permission/update")
@require_role(UserRole.ADMIN)
async def update_permission(
    request: Request,
    data: UpdatePermissionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    更新用户权限（管理员）
    验证用户存在性并更新角色
    """
    try:
        logger.info(f"管理员尝试更新用户权限，用户ID: {data.user_id}，新角色: {data.role}")
        
        # 验证用户存在性
        user = await get_entity_by_id(db, PlatformAccount, data.user_id)
        if not user:
            logger.warning(f"用户不存在: {data.user_id}")
            raise HTTPException(status_code=404, detail="用户不存在")
            
        # 防止修改超级管理员权限
        if user.role == UserRole.SUPER_ADMIN and data.role != UserRole.SUPER_ADMIN:
            logger.warning(f"尝试修改超级管理员权限，用户ID: {data.user_id}")
            raise HTTPException(status_code=403, detail="无权修改超级管理员权限")
            
        # 记录权限变更前的信息
        old_role = user.role
        
        # 事务处理，更新用户角色
        try:
            await db.begin()
            await update_entity(db, PlatformAccount, data.user_id, role=data.role)
            
            # 如果有变更原因，记录日志
            if data.reason:
                logger.info(f"用户 {data.user_id} 角色从 {old_role} 变更为 {data.role}，原因: {data.reason}")
            else:
                logger.info(f"用户 {data.user_id} 角色从 {old_role} 变更为 {data.role}")
            
            await db.commit()
        except Exception as e:
            await db.rollback()
            logger.error(f"更新用户权限时发生错误: {str(e)}")
            raise HTTPException(status_code=500, detail="更新用户权限失败，数据库操作错误")
            
        return {"msg": "权限已更新", "user_id": data.user_id, "old_role": old_role, "new_role": data.role}
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"更新用户权限时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新用户权限失败: {str(e)}")

# =============================================================================
# 系统日志管理模块
# =============================================================================
@router.get("/system/logs")
@require_role(UserRole.ADMIN)
async def get_system_logs(
    request: Request,
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(10, description="每页数量", ge=1, le=100),
    log_level: Optional[str] = Query(None, description="日志级别过滤: INFO, WARNING, ERROR"),
    start_time: Optional[datetime] = Query(None, description="开始时间"),
    end_time: Optional[datetime] = Query(None, description="结束时间"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取系统日志（管理员）
    获取系统操作日志，支持按级别和时间范围过滤
    """
    try:
        logger.info(f"管理员请求系统日志，页码: {page}，每页数量: {page_size}")
        
        # 注意：实际应用中，应该有专门的系统日志表
        # 这里仅作为示例，返回模拟数据
        
        # 模拟系统日志数据
        mock_logs = [
            {
                "id": 1,
                "level": "INFO",
                "source": "system",
                "message": "系统启动成功",
                "created_at": datetime.now() - timedelta(hours=24)
            },
            {
                "id": 2,
                "level": "INFO",
                "source": "auth",
                "message": "用户 admin 登录成功",
                "created_at": datetime.now() - timedelta(hours=12)
            },
            {
                "id": 3,
                "level": "WARNING",
                "source": "payment",
                "message": "订单 123 支付超时",
                "created_at": datetime.now() - timedelta(hours=6)
            },
            {
                "id": 4,
                "level": "ERROR",
                "source": "database",
                "message": "数据库连接暂时中断",
                "created_at": datetime.now() - timedelta(hours=3)
            },
            {
                "id": 5,
                "level": "INFO",
                "source": "order",
                "message": "订单 456 已完成",
                "created_at": datetime.now() - timedelta(hours=1)
            }
        ]
        
        # 根据参数过滤日志
        filtered_logs = mock_logs
        if log_level:
            filtered_logs = [log for log in filtered_logs if log["level"] == log_level.upper()]
        if start_time:
            filtered_logs = [log for log in filtered_logs if log["created_at"] >= start_time]
        if end_time:
            filtered_logs = [log for log in filtered_logs if log["created_at"] <= end_time]
        
        # 按时间降序排序
        filtered_logs.sort(key=lambda x: x["created_at"], reverse=True)
        
        # 分页
        total = len(filtered_logs)
        offset = (page - 1) * page_size
        paginated_logs = filtered_logs[offset:offset + page_size]
        
        logger.info(f"成功获取系统日志，共 {total} 条记录")
        return {
            "logs": paginated_logs,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"获取系统日志时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取系统日志失败: {str(e)}")

# =============================================================================
# 打手管理模块
# =============================================================================
class ReviewWorkerApplicationRequest(BaseModel):
    application_id: int = Field(..., description="申请ID")
    approve: bool = Field(..., description="是否通过")
    reason: Optional[str] = Field(None, description="审核原因", max_length=200)

@router.get("/worker/apply/list")
@require_role(UserRole.ADMIN)
async def list_worker_applications(
    request: Request,
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(10, description="每页数量", ge=1, le=100),
    status: Optional[str] = Query(None, description="申请状态: PENDING, APPROVED, REJECTED"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取打手申请列表（管理员）
    支持分页和状态过滤
    """
    try:
        logger.info(f"管理员请求打手申请列表，页码: {page}，每页数量: {page_size}")
        
        # 构建查询语句
        stmt = select(WorkerApplication)
        
        # 添加状态过滤
        if status:
            stmt = stmt.where(WorkerApplication.status == status)
            logger.info(f"添加申请状态过滤: {status}")
        
        # 排序（按申请时间降序）
        stmt = stmt.order_by(WorkerApplication.created_at.desc())
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        applications = result.scalars().all()
        
        # 查询总条数
        count_stmt = select(func.count()).select_from(WorkerApplication)
        if status: count_stmt = count_stmt.where(WorkerApplication.status == status)
        count_result = await db.execute(count_stmt)
        total = count_result.scalar_one()
        
        # 格式化返回结果
        applications_list = []
        for app in applications:
            # 获取申请人信息
            user = await get_entity_by_id(db, PlatformAccount, app.user_id)
            user_info = None
            if user:
                # 敏感信息脱敏处理
                user_info = {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email
                }
                
            application_info = {
                "id": app.id,
                "user_id": app.user_id,
                "user_info": user_info,
                "experience": app.experience,
                "game_ids": app.game_ids,
                "status": app.status,
                "created_at": app.created_at,
                "reviewed_at": app.reviewed_at,
                "reviewed_by": app.reviewed_by,
                "review_reason": app.review_reason
            }
            applications_list.append(application_info)
        
        logger.info(f"成功获取打手申请列表，共 {total} 条记录")
        return {
            "applications": applications_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"获取打手申请列表时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取打手申请列表失败: {str(e)}")

@router.post("/worker/apply/review")
@require_role(UserRole.SUPER_ADMIN)
async def review_worker_application(
    request: Request,
    data: ReviewWorkerApplicationRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    审核打手申请（管理员）
    处理用户的打手申请，可通过或拒绝
    """
    try:
        logger.info(f"管理员尝试审核打手申请，申请ID: {data.application_id}，是否通过: {data.approve}")
        
        # 验证申请存在性
        application = await get_entity_by_id(db, WorkerApplication, data.application_id)
        if not application:
            logger.warning(f"打手申请不存在: {data.application_id}")
            raise HTTPException(status_code=404, detail="打手申请不存在")
            
        # 验证申请状态是否可审核
        if application.status != "PENDING":
            logger.warning(f"申请 {data.application_id} 当前状态不可审核: {application.status}")
            raise HTTPException(status_code=400, detail=f"申请当前状态不可审核，当前状态: {application.status}")
            
        # 获取当前管理员信息
        admin_id = getattr(request.state, "user_id", 0)  # 假设管理员ID存储在请求状态中
        
        # 事务处理
        try:
            await db.begin()
            
            # 更新申请状态
            new_status = "APPROVED" if data.approve else "REJECTED"
            await update_entity(
                db, 
                WorkerApplication, 
                data.application_id,
                status=new_status,
                reviewed_at=datetime.now(),
                reviewed_by=admin_id,
                review_reason=data.reason
            )
            
            # 如果通过申请，更新用户角色
            if data.approve:
                await update_entity(db, PlatformAccount, application.user_id, role=UserRole.WORKER)
                logger.info(f"打手申请 {data.application_id} 已通过，用户 {application.user_id} 角色已更新为 WORKER")
            else:
                logger.info(f"打手申请 {data.application_id} 已拒绝")
            
            await db.commit()
        except Exception as e:
            await db.rollback()
            logger.error(f"审核打手申请时发生错误: {str(e)}")
            raise HTTPException(status_code=500, detail="审核打手申请失败，数据库操作错误")
            
        return {
            "msg": "已通过打手申请" if data.approve else "已拒绝打手申请",
            "application_id": data.application_id,
            "status": new_status
        }
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"审核打手申请时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"审核打手申请失败: {str(e)}")

@router.get("/worker/list")
@require_role(UserRole.ADMIN)
async def list_workers(
    request: Request,
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(10, description="每页数量", ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    获取打手列表（管理员）
    查看所有已通过的打手信息
    """
    try:
        logger.info(f"管理员请求打手列表，页码: {page}，每页数量: {page_size}")
        
        # 构建查询语句
        stmt = select(PlatformAccount).where(PlatformAccount.role == UserRole.WORKER)
        
        # 排序
        stmt = stmt.order_by(PlatformAccount.created_at.desc())
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        workers = result.scalars().all()
        
        # 查询总条数
        count_stmt = select(func.count()).select_from(PlatformAccount).where(PlatformAccount.role == UserRole.WORKER)
        count_result = await db.execute(count_stmt)
        total = count_result.scalar_one()
        
        # 格式化返回结果
        workers_list = []
        for w in workers:
            # 查询该打手的订单统计信息（已完成的订单数量）
            completed_orders_query = """
                SELECT COUNT(*) as completed_orders
                FROM orders
                WHERE worker_id = :worker_id AND status = :status
            """
            completed_orders_result = await execute_query(db, completed_orders_query, {
                "worker_id": w.id,
                "status": OrderStatus.COMPLETED
            })
            completed_orders = completed_orders_result[0]["completed_orders"] if completed_orders_result else 0
            
            worker_info = {
                "id": w.id,
                "username": w.username,
                "email": w.email,
                "created_at": w.created_at,
                "last_login": w.last_login,
                "completed_orders": completed_orders,
                "worker_data": w.worker_data  # 假设worker_data字段存储打手的额外信息
            }
            workers_list.append(worker_info)
        
        logger.info(f"成功获取打手列表，共 {total} 条记录")
        return {
            "workers": workers_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"获取打手列表时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取打手列表失败: {str(e)}")

# =============================================================================
# 数据统计与分析模块
# =============================================================================
@router.get("/dashboard/stats")
@require_role(UserRole.SUPER_ADMIN)
async def get_dashboard_stats(
    request: Request,
    period: str = Query("7d", description="统计周期: 1d, 7d, 30d, 90d"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取管理仪表盘统计数据（管理员）
    提供系统运营的关键指标统计
    """
    try:
        logger.info(f"管理员请求仪表盘统计数据，统计周期: {period}")
        
        # 根据周期计算开始时间
        now = datetime.now()
        if period == "1d":
            start_time = now - timedelta(days=1)
        elif period == "7d":
            start_time = now - timedelta(days=7)
        elif period == "30d":
            start_time = now - timedelta(days=30)
        elif period == "90d":
            start_time = now - timedelta(days=90)
        else:
            raise HTTPException(status_code=400, detail="无效的统计周期")
            
        # 查询总用户数
        total_users_query = "SELECT COUNT(*) as total_users FROM platform_accounts"
        total_users_result = await execute_query(db, total_users_query)
        total_users = total_users_result[0]["total_users"] if total_users_result else 0
        
        # 查询新增用户数
        new_users_query = """
            SELECT COUNT(*) as new_users 
            FROM platform_accounts 
            WHERE created_at >= :start_time
        """
        new_users_result = await execute_query(db, new_users_query, {"start_time": start_time})
        new_users = new_users_result[0]["new_users"] if new_users_result else 0
        
        # 查询总订单数和总交易额
        orders_query = """
            SELECT COUNT(*) as total_orders, SUM(price) as total_amount 
            FROM orders
        """
        orders_result = await execute_query(db, orders_query)
        total_orders = orders_result[0]["total_orders"] if orders_result else 0
        total_amount = orders_result[0]["total_amount"] if orders_result and orders_result[0]["total_amount"] else 0
        
        # 查询新增订单数和新增交易额
        new_orders_query = """
            SELECT COUNT(*) as new_orders, SUM(price) as new_amount 
            FROM orders 
            WHERE created_at >= :start_time
        """
        new_orders_result = await execute_query(db, new_orders_query, {"start_time": start_time})
        new_orders = new_orders_result[0]["new_orders"] if new_orders_result else 0
        new_amount = new_orders_result[0]["new_amount"] if new_orders_result and new_orders_result[0]["new_amount"] else 0
        
        # 查询各状态订单数量
        order_status_query = """
            SELECT status, COUNT(*) as count 
            FROM orders 
            GROUP BY status
        """
        order_status_result = await execute_query(db, order_status_query)
        order_status_distribution = [
            {"status": row["status"], "count": row["count"]}
            for row in order_status_result
        ]
        
        logger.info(f"成功获取仪表盘统计数据")
        return {
            "total_users": total_users,
            "new_users": new_users,
            "total_orders": total_orders,
            "total_amount": total_amount,
            "new_orders": new_orders,
            "new_amount": new_amount,
            "order_status_distribution": order_status_distribution,
            "period": period,
            "time_range": {"start": start_time, "end": now}
        }
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"获取仪表盘统计数据时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取仪表盘统计数据失败: {str(e)}")

# =============================================================================
# 邀请码管理模块
# =============================================================================
class GenerateInvitationCodeRequest(BaseModel):
    max_usage: Optional[int] = Field(default=10, ge=1, description="邀请码最大使用次数")
    expire_days: Optional[int] = Field(default=7, ge=1, description="邀请码有效期（天）")
    role: str = Field(..., description="当前用户角色")
    created_by: int = Field(..., description="当前用户ID")

@router.get("/invitation-codes/list")
@require_role(UserRole.ADMIN)
async def list_invitation_codes(
    request: Request,
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(100, description="每页数量", ge=1, le=100),
    status: Optional[str] = Query(None, description="邀请码状态过滤: active, inactive, used, expired"),
    code: Optional[str] = Query(None, description="邀请码搜索"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取邀请码列表（管理员）
    支持分页、状态过滤和邀请码搜索
    """
    try:
        logger.info(f"管理员请求邀请码列表，页码: {page}，每页数量: {page_size}")
        
        # 构建查询语句
        stmt = select(InvitationCode)
        
        # 添加过滤条件
        if status:
            stmt = stmt.where(InvitationCode.status == status)
            logger.info(f"添加邀请码状态过滤: {status}")
        if code:
            stmt = stmt.where(InvitationCode.code.contains(code))
            logger.info(f"添加邀请码搜索: {code}")
        
        # 排序（按创建时间降序）
        stmt = stmt.order_by(InvitationCode.created_at.desc())
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        invitation_codes = result.scalars().all()
        
        # 查询总条数
        count_stmt = select(func.count()).select_from(InvitationCode)
        if status: count_stmt = count_stmt.where(InvitationCode.status == status)
        if code: count_stmt = count_stmt.where(InvitationCode.code.contains(code))
        count_result = await db.execute(count_stmt)
        total = count_result.scalar_one()
        
        # 格式化返回结果
        codes_list = []
        for code in invitation_codes:
            code_info = {
                "id": code.id,
                "code": code.code,
                "created_by": code.created_by,
                "status": code.status,
                "usage_count": code.usage_count,
                "max_usage": code.max_usage,
                "expires_at": code.expires_at.isoformat() if code.expires_at else None,
                "created_at": code.created_at.isoformat(),
                "updated_at": code.updated_at.isoformat()
            }
            codes_list.append(code_info)
        
        logger.info(f"成功获取邀请码列表，共 {total} 条记录")
        return {
            "invitation_codes": codes_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except Exception as e:
        logger.error(f"获取邀请码列表时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取邀请码列表失败: {str(e)}")

@router.post("/generate-invitation-code")
@require_role(UserRole.SUPER_ADMIN)
async def generate_invitation_code(
    request: Request,
    data: GenerateInvitationCodeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    生成邀请码接口（超级管理员权限）
    根据前端传递的参数生成唯一的邀请码，包含使用次数限制和有效期
    """
    try:
        # 1. 验证管理员身份
        admin_id = getattr(request.state, "user_id", None)
        if not admin_id:
            logger.warning("生成邀请码失败：无法获取管理员ID")
            raise HTTPException(
                status_code=http_status.HTTP_401_UNAUTHORIZED,
                detail="无法验证管理员身份"
            )
        
        # 2. 验证管理员账号存在性
        admin = await get_entity_by_id(db, PlatformAccount, admin_id)
        if not admin:
            logger.warning(f"生成邀请码失败：管理员账号不存在，ID: {admin_id}")
            raise HTTPException(
                status_code=http_status.HTTP_401_UNAUTHORIZED,
                detail="管理员账号不存在"
            )
        
        # 3. 记录请求信息
        logger.info(f"收到生成邀请码请求 - 管理员ID: {admin_id}, 角色: {admin.role}, 使用次数: {data.max_usage}, 有效期: {data.expire_days}天")
        
        # 4. 生成唯一邀请码
        code = None
        max_attempts = 5  # 设置最大尝试次数以避免无限循环
        for _ in range(max_attempts):
            temp_code = secrets.token_urlsafe(12)[:16].replace('-', '').replace('_', '')
            # 检查邀请码是否已存在
            existing = await db.execute(select(InvitationCode).where(InvitationCode.code == temp_code))
            if not existing.scalar_one_or_none():
                code = temp_code
                break
        
        if not code:
            logger.error(f"生成邀请码失败：无法生成唯一邀请码，尝试次数: {max_attempts}")
            raise HTTPException(
                status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="生成邀请码失败，请稍后重试"
            )
        
        # 5. 计算过期时间
        expires_at = datetime.now() + timedelta(days=data.expire_days)
        
        # 6. 创建邀请码实体
        invitation_code = InvitationCode(
            code=code,
            created_by=admin_id,
            max_usage=data.max_usage,
            expires_at=expires_at,
            status="active"
        )
        
        # 7. 保存到数据库
        await create_entity(db, invitation_code)
        
        # 8. 记录成功日志并返回结果
        logger.info(f"邀请码生成成功 - 码值: {code}, 创建者ID: {admin_id}, 过期时间: {expires_at}")
        
        return {
            "msg": "邀请码生成成功",
            "code": code,
            "created_by": admin_id,
            "max_usage": data.max_usage,
            "expires_at": expires_at.isoformat()
        }
        
    except HTTPException as e:
        # 业务异常直接抛出
        raise
    except Exception as e:
        # 捕获并记录其他异常
        logger.error(f"生成邀请码过程中发生错误: {str(e)}")
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="生成邀请码过程中发生错误"
        )

@router.delete("/invitation-codes/{code_id}/delete")
@require_role(UserRole.SUPER_ADMIN)
async def delete_invitation_code(
    request: Request,
    code_id: int = Path(..., description="邀请码ID", ge=1),
    role: str = Query(..., description="当前用户角色"),
    db: AsyncSession = Depends(get_db)
):
    """
    删除邀请码（超级管理员）
    修复事务冲突问题
    """
    try:
        logger.info(f"删除邀请码请求，ID: {code_id}, 操作角色: {role}")
        
        # 查找邀请码
        invitation_code = await get_entity_by_id(db, InvitationCode, code_id)
        if not invitation_code:
            logger.warning(f"邀请码不存在，ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="邀请码不存在"
            )
        
        # 检查邀请码是否已被使用
        if invitation_code.usage_count > 0:
            logger.warning(f"尝试删除已使用的邀请码，ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="已使用的邀请码不允许删除，建议禁用"
            )
        
        # 关键修复：删除手动开启事务的代码，使用会话默认事务
        # 直接执行删除操作（不再需要 await db.begin()）
        delete_success = await delete_entity(db, InvitationCode, id=code_id)
        
        if not delete_success:
            logger.warning(f"删除邀请码失败，未找到ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="邀请码不存在"
            )
        
        # 提交事务（如果会话工具需要显式提交）
        await db.commit()
        
        logger.info(f"邀请码删除成功，ID: {code_id}")
        return {
            "msg": "邀请码删除成功",
            "code_id": code_id
        }
        
    except HTTPException as e:
        # 发生业务异常时回滚
        await db.rollback()
        raise
    except Exception as e:
        # 发生未知错误时回滚
        await db.rollback()
        logger.error(f"删除邀请码过程中发生错误: {str(e)}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除邀请码过程中发生错误")


# 请求模型定义
class UpdateInvitationCodeStatusRequest(BaseModel):
    status: str = Field(..., description="邀请码状态", pattern="^(active|inactive)$")

@router.post("/invitation-codes/{code_id}/status")
@require_role(UserRole.SUPER_ADMIN)
async def update_invitation_code_status(
    request: Request,
    code_id: int = Path(..., description="邀请码ID"),
    status_request: UpdateInvitationCodeStatusRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """
    更新邀请码状态（超级管理员）
    根据前端传递的status参数，将邀请码状态设置为'active'（启用）或'inactive'（禁用）
    """
    try:
        new_status = status_request.status
        logger.info(f"更新邀请码状态请求，ID: {code_id}，目标状态: {new_status}")
        
        # 查找邀请码
        invitation_code = await get_entity_by_id(db, InvitationCode, code_id)
        if not invitation_code:
            logger.warning(f"邀请码不存在，ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="邀请码不存在"
            )
        
        # 检查邀请码是否已经是目标状态
        if invitation_code.status == new_status:
            logger.warning(f"邀请码已处于目标状态，ID: {code_id}，当前状态: {invitation_code.status}")
            action_text = "启用" if new_status == "active" else "禁用"
            return {
                "msg": f"邀请码已{invitation_code.status}，无需{action_text}",
                "code_id": code_id,
                "current_status": invitation_code.status
            }
        
        # 执行状态更新操作
        updated = await update_entity(
            db, 
            InvitationCode, 
            code_id, 
            status=new_status,
            updated_at=datetime.now()
        )
        
        if not updated:
            logger.warning(f"更新邀请码状态失败，未找到ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="邀请码不存在"
            )
        
        # 获取更新后的邀请码信息
        updated_invitation_code = await get_entity_by_id(db, InvitationCode, code_id)
        
        action_text = "启用" if new_status == "active" else "禁用"
        logger.info(f"邀请码{action_text}成功，ID: {code_id}")
        return {
            "msg": f"邀请码{action_text}成功",
            "code_id": code_id,
            "new_status": updated_invitation_code.status
        }
        
    except HTTPException as e:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"更新邀请码状态过程中发生错误: {str(e)}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="更新邀请码状态过程中发生错误")

@router.post("/invitation-codes/{code_id}/enable")
@require_role(UserRole.SUPER_ADMIN)
async def enable_invitation_code(
    request: Request,
    code_id: int = Path(..., description="邀请码ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    启用邀请码（超级管理员）
    将邀请码状态重新设置为'active'，使其可以再次被使用
    """
    try:
        logger.info(f"启用邀请码请求，ID: {code_id}")
        
        # 查找邀请码
        invitation_code = await get_entity_by_id(db, InvitationCode, code_id)
        if not invitation_code:
            logger.warning(f"邀请码不存在，ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="邀请码不存在"
            )
        
        # 检查邀请码是否已过期
        if invitation_code.expires_at and invitation_code.expires_at < datetime.now():
            logger.warning(f"尝试启用已过期的邀请码，ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="已过期的邀请码无法启用"
            )
        
        # 检查邀请码是否已达最大使用次数
        if invitation_code.usage_count >= invitation_code.max_usage:
            logger.warning(f"尝试启用已达最大使用次数的邀请码，ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="已达最大使用次数的邀请码无法启用"
            )
        
        # 检查邀请码状态
        if invitation_code.status == "active":
            logger.warning(f"邀请码已处于激活状态，ID: {code_id}")
            return {
                "msg": "邀请码已处于激活状态，无需启用",
                "code_id": code_id,
                "current_status": invitation_code.status
            }
        
        # 执行启用操作
        updated = await update_entity(
            db, 
            InvitationCode, 
            code_id, 
            status="active",
            updated_at=datetime.now()
        )
        
        if not updated:
            logger.warning(f"更新邀请码状态失败，未找到ID: {code_id}")
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="邀请码不存在"
            )
        
        # 获取更新后的邀请码信息
        updated_invitation_code = await get_entity_by_id(db, InvitationCode, code_id)
        
        logger.info(f"邀请码启用成功，ID: {code_id}")
        return {
            "msg": "邀请码启用成功",
            "code_id": code_id,
            "new_status": updated_invitation_code.status
        }
        
    except HTTPException as e:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"启用邀请码过程中发生错误: {str(e)}")
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail="启用邀请码过程中发生错误")
