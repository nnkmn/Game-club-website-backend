from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from app.database.sql import async_session, create_entity, get_entity_by_id, update_entity, execute_query
from app.database.modal import Order, PlatformAccount, GameAccount, OrderStatus, OrderType, UserRole, PaymentTransaction
from app.middlewares.verification import require_role
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field, validator
from typing import Optional, List
import logging
import os
from datetime import datetime, timedelta

# 配置日志记录器
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

router = APIRouter()

class ConfirmPaymentRequest(BaseModel):
    order_id: int = Field(..., description="订单ID")
    payment_method: str = Field(..., description="支付方式", min_length=1, max_length=50)
    transaction_id: str = Field(..., description="交易ID", min_length=1, max_length=100)
    amount: float = Field(..., description="支付金额", ge=0)

    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError("支付金额必须大于0")
        return v

class CreateOrderRequest(BaseModel):
    created_by: int = Field(..., description="创建者用户ID")
    game_account_id: int = Field(..., description="游戏账户ID")
    type: OrderType = Field(..., description="订单类型")
    sub_type: Optional[str] = Field(None, description="订单子类型", max_length=50)
    special_request: Optional[str] = Field(None, description="特殊要求", max_length=200) # 新增字段，支持用户特殊要求

class CancelOrderRequest(BaseModel):
    order_id: int = Field(..., description="订单ID")
    user_id: int = Field(..., description="用户ID")
    reason: Optional[str] = Field(None, description="取消原因", max_length=200) # 新增字段，记录取消原因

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

async def validate_order_status_transition(db: AsyncSession, order_id: int, current_status: OrderStatus, target_status: OrderStatus):
    """
    验证订单状态转换是否合法
    定义了订单状态转换的规则，确保订单只能按照预期的流程进行状态变更
    """
    # 定义合法的状态转换路径，支持所有OrderStatus枚举值
    valid_transitions = {
        OrderStatus.PENDING: [OrderStatus.ACCEPTED, OrderStatus.CANCELLED],
        OrderStatus.PENDING_PAYMENT: [OrderStatus.PAID, OrderStatus.CANCELLED, OrderStatus.REFUNDING],
        OrderStatus.PAID: [OrderStatus.IN_PROGRESS, OrderStatus.CANCELLED, OrderStatus.REFUNDING],
        OrderStatus.ACCEPTED: [OrderStatus.IN_PROGRESS, OrderStatus.CANCELLED],
        OrderStatus.IN_PROGRESS: [OrderStatus.COMPLETED, OrderStatus.PENDING_REVIEW, OrderStatus.CANCELLED, OrderStatus.FAILED],
        OrderStatus.PENDING_REVIEW: [OrderStatus.COMPLETED, OrderStatus.REJECTED],
        OrderStatus.REJECTED: [OrderStatus.IN_PROGRESS],
        OrderStatus.REFUNDING: [OrderStatus.REFUNDED],
        OrderStatus.COMPLETED: [],
        OrderStatus.CANCELLED: [],
        OrderStatus.FAILED: [],
        OrderStatus.REFUNDED: []
    }
    
    order = await get_entity_by_id(db, Order, order_id)
    if not order:
        logger.warning(f"订单不存在: {order_id}")
        raise HTTPException(status_code=404, detail="订单不存在")
    
    if order.status != current_status:
        logger.warning(f"订单状态不匹配，期望: {current_status}，实际: {order.status}")
        raise HTTPException(status_code=400, detail=f"订单状态不匹配，当前状态: {order.status}")
    
    if target_status not in valid_transitions.get(current_status, []):
        logger.warning(f"订单状态转换不合法: {current_status} -> {target_status}")
        raise HTTPException(status_code=400, detail=f"订单状态转换不合法: {current_status} -> {target_status}")
    
    return order

@router.post("/create")
@require_role(UserRole.USER)
async def create_order(request: Request, data: CreateOrderRequest, db: AsyncSession = Depends(get_db)):
    """
    创建新订单
    验证用户和游戏账户存在性，并创建待支付状态的订单
    """
    try:
        logger.info(f"用户 {data.created_by} 尝试创建订单，游戏账户ID: {data.game_account_id}，订单类型: {data.type}")
        
        # 验证用户是否存在
        user = await get_user_by_id(db, data.created_by)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")

        # 验证游戏账户是否存在
        game_account = await get_game_account_by_id(db, data.game_account_id)
        if not game_account:
            raise HTTPException(status_code=404, detail="游戏账户不存在")

        # 验证游戏账户是否属于该用户
        if game_account.user_id != data.created_by:
            raise HTTPException(status_code=403, detail="游戏账户不属于该用户")

        # 计算默认价格
        price = 50.0  # 默认价格，实际应用中可能需要根据服务类型、游戏难度等计算

        # 创建订单
        new_order = Order(
            created_by=data.created_by,
            game_account_id=data.game_account_id,
            order_type=data.type,
            status=OrderStatus.PENDING_PAYMENT.value,  # 修复：使用.value属性将枚举转换为字符串
            price=price,
            title="代练订单",  # 可以根据业务需求动态设置
            description="代练服务订单",  # 可以根据业务需求动态设置
        )

        await create_entity(db, new_order)

        return OrderCreateResponse(
            code=0,
            message="订单创建成功",
            order_id=new_order.id
        )
    except HTTPException as e:
        logger.error(f"创建订单时HTTP错误: {e.detail}")
        raise e
    except Exception as e:
        logger.error(f"创建订单时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail="服务器内部错误")

@router.get("/info")
@require_role(UserRole.USER)
async def get_order_info(request: Request, order_id: int = Query(..., description="订单ID"), db: AsyncSession = Depends(get_db)):
    """
    获取订单详细信息
    验证订单存在性并返回详细信息
    """
    try:
        logger.info(f"请求获取订单信息: {order_id}")
        
        order = await get_entity_by_id(db, Order, order_id)
        if not order:
            logger.warning(f"订单不存在: {order_id}")
            raise HTTPException(status_code=404, detail="订单不存在")
            
        # 获取当前请求的用户ID（从请求中或token中提取）
        user_id = getattr(request.state, "user_id", None)
        if not user_id:
            # 尝试从数据库中获取user_id（假设存在于请求对象中）
            user_id = getattr(request, "user_id", None)
            
        # 验证用户权限（仅允许订单创建者和管理员查看订单信息）
        if user_id and order.created_by != user_id:
            logger.warning(f"用户 {user_id} 无权查看订单 {order_id}")
            raise HTTPException(status_code=403, detail="无权查看该订单")
            
        # 获取关联的游戏账户信息
        game_account = await get_entity_by_id(db, GameAccount, order.game_account_id)
        game_account_info = None
        if game_account:
            game_account_info = {
                "id": game_account.id,
                "game_name": game_account.game_name,
                "server_name": game_account.server_name,
                "game_uid": game_account.game_uid
            }
            
        order_info = {
            "id": order.id,
            "created_by": order.created_by,
            "game_account_id": order.game_account_id,
            "game_account": game_account_info,
            "type": order.type,
            "sub_type": order.sub_type,
            "status": order.status,
            "price": order.price,
            "special_request": order.special_request,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "worker_id": order.worker_id
        }
        
        logger.info(f"成功获取订单信息: {order_id}")
        return {"order": order_info}
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"获取订单信息时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单信息失败: {str(e)}")

@router.post("/cancel")
@require_role(UserRole.USER)
async def cancel_order(request: Request, data: CancelOrderRequest, db: AsyncSession = Depends(get_db)):
    """
    取消订单
    验证订单存在性、用户权限和订单状态，将待支付状态的订单改为退款中
    """
    try:
        logger.info(f"用户 {data.user_id} 尝试取消订单: {data.order_id}")
        
        # 验证订单存在性和用户权限
        order = await get_entity_by_id(db, Order, data.order_id)
        if not order:
            logger.warning(f"订单不存在: {data.order_id}")
            raise HTTPException(status_code=404, detail="订单不存在")
            
        if order.created_by != data.user_id:
            logger.warning(f"用户 {data.user_id} 无权取消订单 {data.order_id}")
            raise HTTPException(status_code=403, detail="无权限取消该订单")
            
        # 验证订单状态是否可取消
        if order.status != OrderStatus.PENDING_PAYMENT:
            logger.warning(f"订单 {data.order_id} 当前状态不可取消: {order.status}")
            raise HTTPException(status_code=400, detail=f"订单当前状态不可取消，当前状态: {order.status}")
            
        # 事务处理，更新订单状态为退款中
        try:
            await db.begin()
            await update_entity(db, Order, data.order_id, status=OrderStatus.REFUNDING, updated_at=datetime.now(), cancel_reason=data.reason)
            await db.commit()
            logger.info(f"订单 {data.order_id} 已取消，状态更新为: {OrderStatus.REFUNDING}")
        except Exception as e:
            await db.rollback()
            logger.error(f"更新订单状态时发生错误: {str(e)}")
            raise HTTPException(status_code=500, detail="取消订单失败，数据库操作错误")
            
        return {"msg": "订单已取消", "order_id": data.order_id, "status": OrderStatus.REFUNDING}
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"取消订单时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"取消订单失败: {str(e)}")

@router.get("/history")
@require_role(UserRole.USER)
async def order_history(
    request: Request,
    user_id: int = Query(..., description="用户ID"),
    page: int = Query(1, description="页码", ge=1),
    page_size: int = Query(10, description="每页数量", ge=1, le=100),
    status: Optional[OrderStatus] = Query(None, description="订单状态过滤"),
    start_time: Optional[datetime] = Query(None, description="开始时间"),
    end_time: Optional[datetime] = Query(None, description="结束时间"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户订单历史
    支持分页、状态过滤和时间范围过滤
    """
    try:
        logger.info(f"请求获取用户订单历史: {user_id}，页码: {page}，每页数量: {page_size}")
        
        # 构建查询语句
        stmt = select(Order).where(Order.created_by == user_id)
        
        # 状态过滤
        if status:
            stmt = stmt.where(Order.status == status)
            logger.info(f"添加状态过滤: {status}")
            
        # 时间范围过滤
        if start_time:
            stmt = stmt.where(Order.created_at >= start_time)
            logger.info(f"添加开始时间过滤: {start_time}")
            
        if end_time:
            stmt = stmt.where(Order.created_at <= end_time)
            logger.info(f"添加结束时间过滤: {end_time}")
            
        # 排序（按创建时间降序）
        stmt = stmt.order_by(Order.created_at.desc())
        
        # 分页
        offset = (page - 1) * page_size
        stmt = stmt.offset(offset).limit(page_size)
        
        # 执行查询
        result = await db.execute(stmt)
        orders = result.scalars().all()
        
        # 查询总条数
        count_stmt = select(Order).where(Order.created_by == user_id)
        if status: count_stmt = count_stmt.where(Order.status == status)
        if start_time: count_stmt = count_stmt.where(Order.created_at >= start_time)
        if end_time: count_stmt = count_stmt.where(Order.created_at <= end_time)
        count_result = await db.execute(select([select(count_stmt).count()]))
        total = count_result.scalar_one()
        
        # 格式化返回结果
        orders_list = [
            {
                "id": o.id,
                "game_account_id": o.game_account_id,
                "type": o.type,
                "sub_type": o.sub_type,
                "status": o.status,
                "price": o.price,
                "created_at": o.created_at,
                "worker_id": o.worker_id
            }
            for o in orders
        ]
        
        logger.info(f"成功获取用户 {user_id} 的订单历史，共 {total} 条记录")
        return {
            "orders": orders_list,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        }
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"获取订单历史时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单历史失败: {str(e)}")

@router.post("/confirm_payment")
async def confirm_payment(request: Request, data: ConfirmPaymentRequest, db: AsyncSession = Depends(get_db)):
    """
    确认订单付款
    验证订单存在性、状态和付款金额，更新订单状态并记录交易信息
    """
    try:
        logger.info(f"尝试确认订单付款: {data.order_id}，支付方式: {data.payment_method}")
        
        # 1. 验证订单是否存在和状态是否正确
        order = await validate_order_status_transition(
            db, data.order_id, OrderStatus.PENDING_PAYMENT, OrderStatus.IN_PROGRESS
        )
        
        # 2. 验证付款金额是否与订单价格匹配（允许微小误差）
        if abs(data.amount - float(order.price)) > 0.01:
            logger.warning(f"付款金额不匹配，订单ID: {data.order_id}，订单价格: {order.price}，付款金额: {data.amount}")
            raise HTTPException(
                status_code=400, 
                detail=f"付款金额不匹配，订单价格: {order.price}，付款金额: {data.amount}"
            )
            
        # 3. 开始事务处理
        try:
            await db.begin()
            
            # 4. 更新订单状态为进行中
            await update_entity(
                db, 
                Order, 
                data.order_id, 
                status=OrderStatus.IN_PROGRESS,
                updated_at=datetime.now(),
                payment_method=data.payment_method,
                transaction_id=data.transaction_id
            )
            
            # 5. 记录付款交易
            payment_transaction = PaymentTransaction(
                order_id=data.order_id,
                user_id=order.created_by,
                amount=data.amount,
                payment_method=data.payment_method,
                transaction_id=data.transaction_id,
                status="SUCCESS",
                created_at=datetime.now()
            )
            await create_entity(db, payment_transaction)
            
            # 6. 提交事务
            await db.commit()
            
            logger.info(f"订单 {data.order_id} 付款已确认，状态更新为: {OrderStatus.IN_PROGRESS}")
            
            # 7. 这里可以添加更多付款确认后的逻辑，例如通知相关方等
            # 注意：这些逻辑应该在事务提交后执行，以避免事务长时间持有
            
            # 8. 返回响应
            return {
                "msg": "订单付款已确认", 
                "order_id": data.order_id, 
                "status": OrderStatus.IN_PROGRESS,
                "transaction_id": data.transaction_id
            }
            
        except Exception as e:
            await db.rollback()
            logger.error(f"确认付款时事务处理失败: {str(e)}")
            raise HTTPException(status_code=500, detail="确认付款失败，数据库操作错误")
            
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"确认订单付款时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"确认订单付款失败: {str(e)}")

@router.get("/stats")
@require_role(UserRole.ADMIN)
async def order_stats(
    request: Request,
    start_time: datetime = Query(..., description="开始时间"),
    end_time: datetime = Query(..., description="结束时间"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取订单统计数据
    仅管理员可访问，提供指定时间范围内的订单统计信息
    """
    try:
        logger.info(f"请求获取订单统计数据，时间范围: {start_time} 至 {end_time}")
        
        # 验证时间范围
        if start_time > end_time:
            raise HTTPException(status_code=400, detail="开始时间不能晚于结束时间")
            
        # 查询各状态订单数量
        status_query = """
            SELECT status, COUNT(*) as count
            FROM orders
            WHERE created_at BETWEEN :start_time AND :end_time
            GROUP BY status
        """
        status_stats = await execute_query(db, status_query, {
            "start_time": start_time,
            "end_time": end_time
        })
        
        # 查询总金额和总订单数
        summary_query = """
            SELECT COUNT(*) as total_orders, SUM(price) as total_amount
            FROM orders
            WHERE created_at BETWEEN :start_time AND :end_time
        """
        summary_stats = await execute_query(db, summary_query, {
            "start_time": start_time,
            "end_time": end_time
        })
        
        logger.info(f"成功获取订单统计数据")
        return {
            "status_distribution": [
                {"status": row["status"], "count": row["count"]}
                for row in status_stats
            ],
            "total_orders": summary_stats[0]["total_orders"] if summary_stats else 0,
            "total_amount": summary_stats[0]["total_amount"] if summary_stats and summary_stats[0]["total_amount"] else 0,
            "time_range": {"start": start_time, "end": end_time}
        }
        
    except HTTPException as e:
        raise
    except Exception as e:
        logger.error(f"获取订单统计数据时发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取订单统计数据失败: {str(e)}")
