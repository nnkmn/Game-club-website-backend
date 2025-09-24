from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from app.database.sql import async_session, get_entity_by_id, get_entities, update_entity, create_entity, get_db
from app.database.modal import Order, PlatformAccount, OrderStatus, UserRole, WorkerApplication
from app.middlewares.verification import require_role
from sqlmodel import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from typing import Optional, List
import logging
from datetime import datetime

# 配置日志记录器
logger = logging.getLogger("worker_router")

router = APIRouter()

class AcceptOrderRequest(BaseModel):
    order_id: int = Field(..., description="订单ID")
    worker_id: int = Field(..., description="打手ID")

class UpdateOrderStatusRequest(BaseModel):
    order_id: int = Field(..., description="订单ID")
    worker_id: int = Field(..., description="打手ID")
    status: OrderStatus = Field(..., description="订单状态")

class ApplyWorkerRequest(BaseModel):
    user_id: int = Field(..., description="用户ID")
    experience: str = Field(..., min_length=10, max_length=500, description="游戏经验描述，至少10个字符")
    preferred_games: List[str] = Field(..., min_items=1, description="擅长的游戏列表，至少一项")
    info: Optional[str] = Field(None, max_length=1000, description="其他补充信息，最多1000个字符")

class OrderFilterRequest(BaseModel):
    game_types: Optional[List[str]] = Field(None, description="游戏类型过滤")
    status: Optional[OrderStatus] = Field(None, description="订单状态过滤")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(10, ge=1, le=100, description="每页数量")

# 验证订单状态转换是否合法
def validate_order_status_transition(current_status: OrderStatus, new_status: OrderStatus) -> bool:
    # 定义合法的状态转换
    valid_transitions = {
        OrderStatus.PENDING_PAYMENT: [OrderStatus.PAID, OrderStatus.CANCELLED],
        OrderStatus.PAID: [OrderStatus.IN_PROGRESS, OrderStatus.CANCELLED],
        OrderStatus.IN_PROGRESS: [OrderStatus.COMPLETED, OrderStatus.PENDING_REVIEW, OrderStatus.CANCELLED],
        OrderStatus.PENDING_REVIEW: [OrderStatus.COMPLETED, OrderStatus.REJECTED],
        OrderStatus.REJECTED: [OrderStatus.IN_PROGRESS],
        OrderStatus.COMPLETED: [],
        OrderStatus.CANCELLED: []
    }
    
    return new_status in valid_transitions.get(current_status, [])

# 检查订单是否可以被指定工人接单
def can_worker_accept_order(order: Order, worker: PlatformAccount) -> bool:
    # 检查订单状态是否为待支付或已支付
    if order.status not in [OrderStatus.PENDING_PAYMENT, OrderStatus.PAID]:
        return False
    
    # 检查工人角色
    if worker.role != UserRole.WORKER:
        return False
    
    # 检查工人是否已有进行中的订单过多
    # 这里可以根据实际业务需求添加更多检查条件
    
    return True

@router.get("/order/available")
@require_role(UserRole.WORKER)
async def get_available_orders(
    request: Request, 
    db: AsyncSession = Depends(get_db),
    game_type: Optional[str] = Query(None, description="游戏类型过滤"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    logger.info(f"获取可用订单请求: 游戏类型={game_type}, 页码={page}, 每页数量={page_size}")
    
    try:
        # 构建查询语句
        stmt = select(Order).where(
            or_(
                Order.status == OrderStatus.PENDING_PAYMENT,
                Order.status == OrderStatus.PAID
            )
        )
        
        # 添加游戏类型过滤
        if game_type:
            stmt = stmt.where(Order.type == game_type)
        
        # 添加分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        orders = result.scalars().all()
        
        # 查询总数量
        count_stmt = select(Order).where(
            or_(
                Order.status == OrderStatus.PENDING_PAYMENT,
                Order.status == OrderStatus.PAID
            )
        )
        if game_type:
            count_stmt = count_stmt.where(Order.type == game_type)
        count_result = await db.execute(count_stmt)
        total_count = len(count_result.scalars().all())
        
        total_pages = (total_count + page_size - 1) // page_size
        
        logger.info(f"获取可用订单成功: 找到 {len(orders)} 个订单，共 {total_count} 个订单")
        return {
            "orders": [{
                "id": o.id, 
                "game_account_id": o.game_account_id, 
                "type": o.type, 
                "sub_type": o.sub_type, 
                "status": o.status,
                "created_at": o.created_at.isoformat()
            } for o in orders],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": total_pages
            }
        }
    except Exception as e:
        logger.error(f"获取可用订单过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取可用订单过程中发生错误")

@router.post("/order/accept")
@require_role(UserRole.WORKER)
async def accept_order(request: Request, data: AcceptOrderRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"接单请求: 订单ID={data.order_id}, 打手ID={data.worker_id}")
    
    try:
        # 开始事务
        try:
            # 获取订单和工人信息
            order = await get_entity_by_id(db, Order, data.order_id)
            worker = await get_entity_by_id(db, PlatformAccount, data.worker_id)
            
            # 验证订单和工人是否存在
            if not order:
                logger.warning(f"订单不存在: ID={data.order_id}")
                raise HTTPException(status_code=404, detail=f"订单不存在: ID={data.order_id}")
            
            if not worker:
                logger.warning(f"工人不存在: ID={data.worker_id}")
                raise HTTPException(status_code=404, detail=f"工人不存在: ID={data.worker_id}")
            
            # 验证工人角色
            if worker.role != UserRole.WORKER:
                logger.warning(f"用户不是打手: ID={data.worker_id}, 角色={worker.role}")
                raise HTTPException(status_code=403, detail="只有打手才能接单")
            
            # 验证订单是否可接单
            if not can_worker_accept_order(order, worker):
                logger.warning(f"订单不可接单: 订单ID={data.order_id}, 当前状态={order.status}")
                raise HTTPException(status_code=400, detail=f"订单当前状态为 {order.status}，不可接单")
            
            # 更新订单状态和分配给的工人
            await update_entity(
                db, 
                Order, 
                data.order_id, 
                status=OrderStatus.IN_PROGRESS,
                assigned_to=data.worker_id,
                started_at=datetime.now()
            )
            
            await db.commit()
            
            logger.info(f"接单成功: 订单ID={data.order_id}, 分配给工人ID={data.worker_id}")
            return {"msg": "接单成功", "order_id": data.order_id, "worker_id": data.worker_id}
        except Exception as tx_err:
            await db.rollback()
            logger.error(f"接单事务回滚: {str(tx_err)}")
            raise
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"接单过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="接单过程中发生错误")

@router.get("/order/my")
@require_role(UserRole.WORKER)
async def my_orders(
    request: Request, 
    worker_id: int = Query(..., description="打手ID"), 
    db: AsyncSession = Depends(get_db),
    status: Optional[OrderStatus] = Query(None, description="订单状态过滤"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    logger.info(f"获取我的订单请求: 打手ID={worker_id}, 状态={status}, 页码={page}, 每页数量={page_size}")
    
    try:
        # 验证工人是否存在
        worker = await get_entity_by_id(db, PlatformAccount, worker_id)
        if not worker or worker.role != UserRole.WORKER:
            logger.warning(f"工人不存在或不是打手: ID={worker_id}")
            raise HTTPException(status_code=404, detail="工人不存在或不是打手")
        
        # 构建查询语句
        stmt = select(Order).where(Order.assigned_to == worker_id)
        
        # 添加状态过滤
        if status:
            stmt = stmt.where(Order.status == status)
        
        # 添加分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        stmt = stmt.order_by(Order.created_at.desc())
        
        # 执行查询
        result = await db.execute(stmt)
        orders = result.scalars().all()
        
        # 查询总数量
        count_stmt = select(Order).where(Order.assigned_to == worker_id)
        if status:
            count_stmt = count_stmt.where(Order.status == status)
        count_result = await db.execute(count_stmt)
        total_count = len(count_result.scalars().all())
        
        total_pages = (total_count + page_size - 1) // page_size
        
        logger.info(f"获取我的订单成功: 找到 {len(orders)} 个订单，共 {total_count} 个订单")
        return {
            "orders": [{
                "id": o.id, 
                "game_account_id": o.game_account_id, 
                "type": o.type, 
                "sub_type": o.sub_type, 
                "status": o.status,
                "created_at": o.created_at.isoformat(),
                "started_at": o.started_at.isoformat() if o.started_at else None
            } for o in orders],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": total_pages
            }
        }
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"获取我的订单过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取我的订单过程中发生错误")

@router.post("/order/update-status")
@require_role(UserRole.WORKER)
async def update_order_status(request: Request, data: UpdateOrderStatusRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"更新订单状态请求: 订单ID={data.order_id}, 打手ID={data.worker_id}, 新状态={data.status}")
    
    try:
        # 开始事务
        try:
            # 获取订单和工人信息
            order = await get_entity_by_id(db, Order, data.order_id)
            worker = await get_entity_by_id(db, PlatformAccount, data.worker_id)
            
            # 验证订单和工人是否存在
            if not order:
                logger.warning(f"订单不存在: ID={data.order_id}")
                raise HTTPException(status_code=404, detail=f"订单不存在: ID={data.order_id}")
            
            if not worker:
                logger.warning(f"工人不存在: ID={data.worker_id}")
                raise HTTPException(status_code=404, detail=f"工人不存在: ID={data.worker_id}")
            
            # 验证工人角色
            if worker.role != UserRole.WORKER:
                logger.warning(f"用户不是打手: ID={data.worker_id}, 角色={worker.role}")
                raise HTTPException(status_code=403, detail="只有打手才能更新订单状态")
            
            # 验证订单是否分配给该工人
            if order.assigned_to != data.worker_id:
                logger.warning(f"订单未分配给该工人: 订单ID={data.order_id}, 工人ID={data.worker_id}")
                raise HTTPException(status_code=403, detail="您无权更新此订单状态")
            
            # 验证状态转换是否合法
            if not validate_order_status_transition(order.status, data.status):
                logger.warning(f"订单状态转换不合法: 当前状态={order.status}, 目标状态={data.status}")
                raise HTTPException(status_code=400, detail=f"订单状态不能从 {order.status} 转换为 {data.status}")
            
            # 准备更新字段
            update_fields = {"status": data.status}
            
            # 根据状态设置时间
            if data.status == OrderStatus.COMPLETED:
                update_fields["completed_at"] = datetime.now()
            elif data.status == OrderStatus.IN_PROGRESS and not order.started_at:
                update_fields["started_at"] = datetime.now()
            
            # 更新订单状态
            await update_entity(db, Order, data.order_id, **update_fields)
            
            await db.commit()
            
            logger.info(f"订单状态更新成功: 订单ID={data.order_id}, 从 {order.status} 转换为 {data.status}")
            return {"msg": "订单状态已更新", "order_id": data.order_id, "status": data.status}
        except Exception as tx_err:
            await db.rollback()
            logger.error(f"更新订单状态事务回滚: {str(tx_err)}")
            raise
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"更新订单状态过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="更新订单状态过程中发生错误")

@router.post("/apply")
@require_role(UserRole.USER)
async def apply_worker(request: Request, data: ApplyWorkerRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"申请成为打手请求: 用户ID={data.user_id}")
    
    try:
        # 开始事务
        try:
            # 获取用户信息
            user = await get_entity_by_id(db, PlatformAccount, data.user_id)
            
            # 验证用户是否存在
            if not user:
                logger.warning(f"用户不存在: ID={data.user_id}")
                raise HTTPException(status_code=404, detail=f"用户不存在: ID={data.user_id}")
            
            # 检查用户是否已经是打手或正在申请中
            if user.role == UserRole.WORKER:
                logger.warning(f"用户已是打手: ID={data.user_id}")
                raise HTTPException(status_code=400, detail="已是打手")
            
            if user.role == UserRole.PENDINGWORKER:
                logger.warning(f"用户正在申请中: ID={data.user_id}")
                raise HTTPException(status_code=400, detail="申请已提交，请等待审核")
            
            # 检查是否有历史申请记录
            stmt = select(WorkerApplication).where(
                WorkerApplication.user_id == data.user_id, 
                WorkerApplication.status == "pending"
            )
            result = await db.execute(stmt)
            existing_application = result.scalar_one_or_none()
            
            if existing_application:
                logger.warning(f"用户已有待审核的申请: ID={data.user_id}")
                raise HTTPException(status_code=400, detail="已有待审核的申请，请等待审核结果")
            
            # 创建新的申请记录
            application = WorkerApplication(
                user_id=data.user_id,
                experience=data.experience,
                preferred_games=",".join(data.preferred_games),
                additional_info=data.info,
                status="pending",
                applied_at=datetime.now()
            )
            
            # 保存申请记录
            await create_entity(db, application)
            
            # 更新用户角色为待审核
            await update_entity(db, PlatformAccount, data.user_id, role=UserRole.PENDINGWORKER)
            
            await db.commit()
            
            logger.info(f"打手申请已提交: 用户ID={data.user_id}, 申请ID={application.id}")
            return {
                "msg": "打手申请已提交，请等待管理员审核", 
                "application_id": application.id,
                "user_id": data.user_id
            }
        except Exception as tx_err:
            await db.rollback()
            logger.error(f"提交打手申请事务回滚: {str(tx_err)}")
            raise
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"提交打手申请过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="提交打手申请过程中发生错误")

@router.get("/apply/status")
@require_role(UserRole.USER)
async def get_apply_status(request: Request, user_id: int = Query(..., description="用户ID"), db: AsyncSession = Depends(get_db)):
    logger.info(f"查询申请状态请求: 用户ID={user_id}")
    
    try:
        # 获取用户信息
        user = await get_entity_by_id(db, PlatformAccount, user_id)
        
        # 验证用户是否存在
        if not user:
            logger.warning(f"用户不存在: ID={user_id}")
            raise HTTPException(status_code=404, detail=f"用户不存在: ID={user_id}")
        
        # 查询申请记录
        stmt = select(WorkerApplication).where(
            WorkerApplication.user_id == user_id
        ).order_by(WorkerApplication.applied_at.desc())
        
        result = await db.execute(stmt)
        application = result.scalar_one_or_none()
        
        # 构建返回结果
        result = {
            "user_id": user.id, 
            "role": user.role,
            "has_application": application is not None
        }
        
        # 如果有申请记录，添加更多详细信息
        if application:
            result["application"] = {
                "id": application.id,
                "status": application.status,
                "applied_at": application.applied_at.isoformat(),
                "processed_at": application.processed_at.isoformat() if application.processed_at else None,
                "admin_comments": application.admin_comments
            }
        
        logger.info(f"查询申请状态成功: 用户ID={user_id}, 角色={user.role}, 有申请记录={application is not None}")
        return result
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"查询申请状态过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="查询申请状态过程中发生错误")

# 新增接口：获取工人统计数据
@router.get("/stats")
@require_role(UserRole.WORKER)
async def get_worker_stats(request: Request, worker_id: int = Query(..., description="工人ID"), db: AsyncSession = Depends(get_db)):
    logger.info(f"获取工人统计数据请求: 工人ID={worker_id}")
    
    try:
        # 验证工人是否存在
        worker = await get_entity_by_id(db, PlatformAccount, worker_id)
        if not worker or worker.role != UserRole.WORKER:
            logger.warning(f"工人不存在或不是打手: ID={worker_id}")
            raise HTTPException(status_code=404, detail="工人不存在或不是打手")
        
        # 查询总订单数
        total_stmt = select(Order).where(Order.assigned_to == worker_id)
        total_result = await db.execute(total_stmt)
        total_orders = len(total_result.scalars().all())
        
        # 查询已完成订单数
        completed_stmt = select(Order).where(
            Order.assigned_to == worker_id,
            Order.status == OrderStatus.COMPLETED
        )
        completed_result = await db.execute(completed_stmt)
        completed_orders = len(completed_result.scalars().all())
        
        # 查询进行中订单数
        in_progress_stmt = select(Order).where(
            Order.assigned_to == worker_id,
            Order.status == OrderStatus.IN_PROGRESS
        )
        in_progress_result = await db.execute(in_progress_stmt)
        in_progress_orders = len(in_progress_result.scalars().all())
        
        # 计算完成率
        completion_rate = 0
        if total_orders > 0:
            completion_rate = (completed_orders / total_orders) * 100
        
        logger.info(f"获取工人统计数据成功: 工人ID={worker_id}, 总订单数={total_orders}, 完成率={completion_rate:.2f}%")
        return {
            "worker_id": worker_id,
            "total_orders": total_orders,
            "completed_orders": completed_orders,
            "in_progress_orders": in_progress_orders,
            "completion_rate": round(completion_rate, 2)
        }
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"获取工人统计数据过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取工人统计数据过程中发生错误")
