from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.database.sql import async_session, get_entity_by_id, create_entity, get_db
from app.database.modal import PlatformAccount, UserRole, GameAccount, Order, DeviceType, PlatformType
from app.middlewares.verification import require_role
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field, ValidationError
from typing import Optional
import hashlib
import re
import logging
import secrets
import asyncio
from datetime import datetime, timedelta
from app.middlewares.jwt import JWTAuth

# 导入邮件服务和验证管理器
from app.email.service import EmailService
from app.email.verification import EmailVerificationManager
from app.utils.password import hash_password, verify_password

# 初始化邮件服务
email_service = EmailService()

# 配置日志记录器
logger = logging.getLogger("platform_router")
router = APIRouter()

# 注册请求模型
class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名长度在3-20个字符之间")
    password: str = Field(..., description="密码至少8位，包含大小写字母、数字和特殊字符")
    email: str = Field(..., description="有效的电子邮箱地址")

    # 验证密码复杂度
    def validate_password(self):
        if len(self.password) < 8:
            raise ValueError("密码长度至少为8位")
        if not re.search(r"[A-Z]", self.password):
            raise ValueError("密码必须包含至少一个大写字母")
        if not re.search(r"[a-z]", self.password):
            raise ValueError("密码必须包含至少一个小写字母")
        if not re.search(r"\d", self.password):
            raise ValueError("密码必须包含至少一个数字")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', self.password):
            raise ValueError("密码必须包含至少一个特殊字符")
        return True

    # 验证用户名格式
    def validate_username(self):
        if not re.match(r"^[a-zA-Z0-9_]{3,20}$", self.username):
            raise ValueError("用户名只能包含字母、数字和下划线，长度在3-20个字符之间")
        return True

    # 验证邮箱格式
    def validate_email(self):
        if not re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", self.email):
            raise ValueError("请输入有效的电子邮箱地址")
        return True

    # 整体验证
    def validate(self):
        self.validate_username()
        self.validate_email()
        self.validate_password()
        return self

# 登录请求模型
class LoginRequest(BaseModel):
    email: str = Field(..., description="有效的电子邮箱地址或用户名")
    password: str = Field(..., description="密码至少8位，包含大小写字母、数字和特殊字符")

    # 验证邮箱或用户名格式
    def validate_email_or_username(self):
        # 不强制要求是邮箱格式，支持用户名登录
        if not self.email or len(self.email.strip()) == 0:
            raise ValueError("邮箱或用户名不能为空")
        return True
    
    # 验证密码复杂度
    def validate_password(self):
        if len(self.password) < 8:
            raise ValueError("密码长度至少为8位")
        if not re.search(r"[A-Z]", self.password):
            raise ValueError("密码必须包含至少一个大写字母")
        if not re.search(r"[a-z]", self.password):
            raise ValueError("密码必须包含至少一个小写字母")
        if not re.search(r"\d", self.password):
            raise ValueError("密码必须包含至少一个数字")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', self.password):
            raise ValueError("密码必须包含至少一个特殊字符")
        return True
    
    # 整体验证
    def validate(self):
        self.validate_email_or_username()
        self.validate_password()
        return self

# 忘记密码请求模型
class ForgotPasswordRequest(BaseModel):
    username: str
    email: str

# 邮箱验证请求模型
class VerifyEmailRequest(BaseModel):
    email: str = Field(
        ..., 
        title="邮箱地址",
        description="用户用于接收验证码的邮箱地址",
        min_length=5,
        max_length=100
    )
    verification_code: str = Field(
        ..., 
        title="验证码",
        description="用户收到的6位数字验证码",
        min_length=6,
        max_length=6
    )

# 重置密码请求模型
class ResetPasswordRequest(BaseModel):
    email: str
    verification_code: str
    new_password: str = Field(..., description="新密码至少8位，包含大小写字母、数字和特殊字符")

    # 验证新密码复杂度
    def validate_password(self):
        if len(self.new_password) < 8:
            raise ValueError("密码长度至少为8位")
        if not re.search(r"[A-Z]", self.new_password):
            raise ValueError("密码必须包含至少一个大写字母")
        if not re.search(r"[a-z]", self.new_password):
            raise ValueError("密码必须包含至少一个小写字母")
        if not re.search(r"\d", self.new_password):
            raise ValueError("密码必须包含至少一个数字")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', self.new_password):
            raise ValueError("密码必须包含至少一个特殊字符")
        return True

    # 整体验证
    def validate(self):
        self.validate_password()
        return self

# 修改密码请求模型
class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., description="新密码至少8位，包含大小写字母、数字和特殊字符")

    # 验证新密码复杂度
    def validate_password(self):
        if len(self.new_password) < 8:
            raise ValueError("密码长度至少为8位")
        if not re.search(r"[A-Z]", self.new_password):
            raise ValueError("密码必须包含至少一个大写字母")
        if not re.search(r"[a-z]", self.new_password):
            raise ValueError("密码必须包含至少一个小写字母")
        if not re.search(r"\d", self.new_password):
            raise ValueError("密码必须包含至少一个数字")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', self.new_password):
            raise ValueError("密码必须包含至少一个特殊字符")
        return True

    # 整体验证
    def validate(self):
        self.validate_password()
        return self

# 发送验证码请求模型
class SendVerificationCodeRequest(BaseModel):
    email: str = Field(
        ..., 
        title="邮箱地址",
        description="用户用于接收验证码的邮箱地址",
        min_length=5,
        max_length=100
    )

# 生成验证码函数
def generate_verification_code():
    return ''.join(secrets.choice('0123456789') for _ in range(6))

# 登录接口 - 同时支持GET和POST方法
@router.get("/login")
@router.post("/login")
async def login(request: Request, data: Optional[LoginRequest] = None, db: AsyncSession = Depends(get_db)):
    logger.info(f"登录请求: {request.method}")
    try:
        # 如果是GET请求，从查询参数获取数据
        if request.method == "GET":
            # 同时支持email和identifier参数名，以兼容前端请求
            email = request.query_params.get("email") or request.query_params.get("identifier")
            password = request.query_params.get("password")
            if not email or not password:
                logger.warning("登录请求缺少邮箱/用户名或密码参数")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="缺少邮箱/用户名或密码参数")
            # 创建LoginRequest对象
            data = LoginRequest(email=email, password=password)
        
        # 验证请求数据
        data.validate()

        # 支持通过邮箱或用户名查询用户
        stmt = select(PlatformAccount).where(
            (PlatformAccount.email == data.email) | (PlatformAccount.username == data.email)
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        # 区分用户不存在和密码错误的情况
        if not user:
            logger.warning(f"登录失败: 账户 {data.email} 未注册")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="当前登录的账户未注册，请前往注册页面注册账户"
            )

        if not verify_password(data.password, user.password_hash):
            logger.warning(f"邮箱 {data.email} 登录失败: 密码错误")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="邮箱或密码错误"
            )

        # 签发 JWT - 不再检查邮箱是否验证
        payload = {"user_id": user.id, "role": user.role}
        token = JWTAuth.create_access_token(payload)

        # 更新用户信息：最后登录时间和JWT令牌
        user.last_login = datetime.now()
        user.jwt = token  # 将JWT令牌存储到用户记录中
        await db.commit()

        logger.info(f"用户 {user.username} (ID: {user.id}) 登录成功，已生成并存储JWT令牌")
        return {
            "msg": "登录成功", 
            "username": user.username, 
            "user_id": user.id, 
            "role": user.role, 
            "token": token
        }

    except ValueError as ve:
        logger.warning(f"登录验证失败: {str(ve)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except HTTPException as he:
        # 重新抛出HTTPException，保留原始状态码和错误信息
        raise he
    except Exception as e:
        logger.error(f"登录过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="登录过程中发生错误")

# 注册接口 - 同时支持GET和POST方法
@router.get("/register")
@router.post("/register")
async def register(request: Request, data: Optional[RegisterRequest] = None, db: AsyncSession = Depends(get_db)):
    logger.info(f"注册请求: {request.method}")
    try:
        # 如果是GET请求，从查询参数获取数据
        if request.method == "GET":
            username = request.query_params.get("username")
            password = request.query_params.get("password")
            email = request.query_params.get("email")
            role = request.query_params.get("role")
            invite_code = request.query_params.get("invite_code")
            if not username or not password or not email:
                logger.warning("注册请求缺少必要参数")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="缺少必要参数")
            # 创建RegisterRequest对象
            data = RegisterRequest(username=username, password=password, email=email, role=role, invite_code=invite_code)

        # 验证请求数据
        data.validate()

        # 检查用户名和邮箱是否已存在
        stmt_username = select(PlatformAccount).where(PlatformAccount.username == data.username)
        stmt_email = select(PlatformAccount).where(PlatformAccount.email == data.email)

        result_username = await db.execute(stmt_username)
        result_email = await db.execute(stmt_email)

        if result_username.scalar_one_or_none():
            logger.warning(f"用户名 {data.username} 已存在")
            raise HTTPException(status_code=405, detail="用户名已存在")
        
        existing_user = result_email.scalar_one_or_none()
        
        # 如果用户存在但未验证，可以重新发送验证邮件
        if existing_user and not existing_user.is_verified:
            logger.info(f"用户 {data.username} 已存在但未验证，重新发送验证邮件")
            # 发送账户已存在的通知邮件
            await email_service.send_notification_email(
                to_email=existing_user.email,
                subject="喵源电竞俱乐部 - 账户已存在",
                content=f"您的邮箱 {existing_user.email} 已注册账户但尚未验证。\n\n请登录平台后，在安全中心里主动申请邮箱验证。\n\n如果您没有注册我们的平台，请忽略此邮件。"
            )
            
            return {"msg": "账户已存在，请登录后在个人中心申请邮箱验证"}
        elif existing_user:
            logger.warning(f"邮箱 {data.email} 已被注册")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="邮箱已被注册")

        # 验证邀请码（如果提供了且角色为worker）
        if data.role and data.role.lower() == UserRole.WORKER.value:
            # 在实际应用中，这里应该验证邀请码的有效性
            # 这里简化处理，假设邀请码是有效的
            logger.info(f"使用邀请码 {data.invite_code} 注册为工作人员")
            # 实际应用中应该更新邀请码的使用次数
            # 这里略过具体实现

        # 创建平台账户，设置为未验证状态（统一设置）
        user_role = UserRole[data.role.upper()] if data.role and data.role.upper() in UserRole.__members__ else UserRole.USER
        user = PlatformAccount(
            username=data.username,
            password_hash=hash_password(data.password),
            email=data.email,
            is_verified=False,
            role=user_role
        )
        await create_entity(db, user)

        # 发送账户注册完成的通知邮件
        await email_service.send_notification_email(
            to_email=user.email,
            subject="喵源电竞俱乐部 - 账户注册成功",
            content=f"恭喜您成功注册喵源电竞俱乐部平台！\n\n您的用户名是：{user.username}\n\n您可以登录平台后，在安全中心里主动申请邮箱验证。\n\n如果您没有注册我们的平台，请忽略此邮件。"
        )

        logger.info(f"用户 {data.username} 注册成功，账户注册完成邮件已发送")
        return {"msg": "注册成功，请检查您的邮箱", "username": user.username}

    except ValueError as ve:
        logger.warning(f"注册验证失败: {str(ve)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"注册过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="注册过程中发生错误")

# JWT验证接口
@router.get("/isjwtvalid")
@router.post("/isjwtvalid")
@require_role(UserRole.USER)
async def is_jwt_valid(request: Request, db: AsyncSession = Depends(get_db)):
    logger.info("JWT验证请求成功")
    return {"msg": "JWT有效"}

# 注销登录接口
@router.get("/logout")
@router.post("/logout")
@require_role(UserRole.USER)
async def logout(request: Request, db: AsyncSession = Depends(get_db)):
    logger.info(f"登出请求: {request.method}")
    
    try:
        authorization = request.headers.get("Authorization")
        if not authorization:
            logger.warning("登出请求缺少授权信息")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="缺少授权信息")
        
        token = authorization.split(" ")[1]
        payload, error = JWTAuth.decode_token(token)
        if error or not payload:
            logger.warning("无效的授权信息")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的授权信息")
        
        user_id = payload.get("user_id")
        stmt = select(PlatformAccount).where(PlatformAccount.id == user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.warning(f"用户不存在: ID={user_id}")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")
        
        # 清除数据库中的 JWT
        if user.jwt != token:
            logger.warning("无效的授权信息")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的授权信息")
        
        user.jwt = None
        await db.commit()
        
        logger.info(f"用户 {user.username} (ID: {user.id}) 已登出")
        return {"msg": "已登出"}
    except Exception as e:
        logger.error(f"登出过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="登出过程中发生错误")

# 获取用户信息接口
@router.get("/info")
@router.post("/info")
@require_role(UserRole.USER)
async def get_user_info(request: Request, db: AsyncSession = Depends(get_db)):
    logger.info(f"获取用户信息请求: {request.method}")
    
    try:
        user_id = None
        
        # 从请求体获取参数 (针对POST请求)
        if request.method == "POST":
            content_type = request.headers.get("Content-Type", "")
            try:
                if "application/json" in content_type:
                    body = await request.json()
                    user_id = body.get("id") or body.get("user_id")
                elif "application/x-www-form-urlencoded" in content_type:
                    body = await request.form()
                    user_id = body.get("id") or body.get("user_id")
            except Exception as e:
                logger.error(f"解析请求体出错: {str(e)}")
        
        # 检查查询参数
        if not user_id:
            user_id = request.query_params.get("id") or request.query_params.get("user_id")
        
        # 转换为整数
        try:
            if user_id:
                user_id = int(user_id)
            else:
                # 从token中获取当前用户ID
                authorization = request.headers.get("Authorization")
                if authorization:
                    token = authorization.split(" ")[1]
                    payload, _ = JWTAuth.decode_token(token)
                    if payload:
                        user_id = payload.get("user_id")
        except ValueError:
            logger.warning(f"用户ID格式错误: {user_id}")
            raise HTTPException(status_code=400, detail=f"用户 ID 必须是整数")
        
        if not user_id:
            logger.warning("缺少用户ID")
            raise HTTPException(status_code=400, detail="缺少用户ID")
        
        user = await get_entity_by_id(db, PlatformAccount, user_id)
        if not user:
            logger.warning(f"用户不存在: ID={user_id}")
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 查询用户绑定的游戏账户（每个用户只能绑定一个）
        stmt = select(GameAccount).where(
            GameAccount.platform_account_id == user_id
        ).where(GameAccount.is_active == True)
        result = await db.execute(stmt)
        game_account = result.scalar_one_or_none()
        
        # 准备返回数据，不包含敏感信息
        user_info = {
            "user_id": user.id,
            "username": user.username,
            "role": user.role,
            "created_at": user.created_at.isoformat(),
            "is_verified": 1 if user.is_verified else 0
        }
        
        # 如果有绑定的游戏账户，添加游戏账户信息
        if game_account:
            user_info.update({
                "game_name": game_account.game_name,
                "game_uid": game_account.game_uid,
                "platform_type": game_account.platform_type.value,
                "device_type": game_account.device_type.value
            })
            logger.info(f"获取用户信息成功: ID={user_id}, 绑定游戏账户名={game_account.game_name}")
        else:
            logger.info(f"获取用户信息成功: ID={user_id}, 绑定游戏账户名=未绑定")
            
        return user_info
    except Exception as e:
        logger.error(f"获取用户信息过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取用户信息过程中发生错误")

# 账户注销接口
@router.delete("/delete_account")
@require_role(UserRole.USER)
async def delete_account(request: Request, db: AsyncSession = Depends(get_db)):
    logger.info(f"账户注销请求: {request.method}")
    try:
        # 获取用户ID
        authorization = request.headers.get("Authorization")
        if not authorization:
            logger.warning("账户注销请求缺少授权信息")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="缺少授权信息"
            )
        
        token = authorization.split(" ")[1]
        payload, error = JWTAuth.decode_token(token)
        if error or not payload:
            logger.warning("无效的授权信息")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的授权信息"
            )
        
        user_id = payload.get("user_id")
        
        # 查找用户
        user = await get_entity_by_id(db, PlatformAccount, user_id)
        if not user:
            logger.warning(f"用户不存在: ID={user_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 验证JWT是否匹配
        if user.jwt != token:
            logger.warning("无效的授权信息")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的授权信息"
            )
        
        # 开始事务
        try:
            await db.begin()
            
            # 查询并删除关联的游戏账户和订单
            # 先查询用户的所有游戏账户
            stmt_game = select(GameAccount).where(GameAccount.platform_account_id == user_id)
            result_game = await db.execute(stmt_game)
            game_accounts = result_game.scalars().all()
            
            # 记录要删除的游戏账户和订单数量
            game_account_count = len(game_accounts)
            order_count = 0
            
            # 删除每个游戏账户关联的订单
            for game_account in game_accounts:
                stmt_order = select(Order).where(Order.game_account_id == game_account.id)
                result_order = await db.execute(stmt_order)
                orders = result_order.scalars().all()
                order_count += len(orders)
                
                for order in orders:
                    await db.delete(order)
                
                # 删除游戏账户
                await db.delete(game_account)
            
            # 先清除JWT令牌
            user.jwt = None
            await db.commit()
            
            # 然后删除用户
            await db.delete(user)
            await db.commit()
            
            logger.info(f"用户 {user.username} (ID: {user_id}) 账户已成功注销，同时删除了 {game_account_count} 个游戏账户和 {order_count} 个订单")
            return {"msg": "账户已成功注销"}
            
        except Exception as tx_err:
            await db.rollback()
            logger.error(f"账户注销事务回滚: {str(tx_err)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="账户注销过程中发生错误"
            )
        
    except HTTPException:
        # 重新抛出已经记录的HTTP异常
        raise
    except Exception as e:
        logger.error(f"账户注销过程中发生错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="账户注销过程中发生错误"
        )

# 忘记密码接口
@router.post("/forgot-password")
async def forgot_password(data: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"忘记密码请求: 用户名={data.username}, 邮箱={data.email}")
    try:
        # 验证用户和邮箱是否匹配
        stmt = select(PlatformAccount).where(
            PlatformAccount.username == data.username,
            PlatformAccount.email == data.email
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.warning(f"用户不存在或邮箱错误: 用户名={data.username}, 邮箱={data.email}")
            raise HTTPException(status_code=404, detail="用户不存在或邮箱错误")
        
        # 生成并存储验证码
        verification_code = await EmailVerificationManager.generate_and_store_verification_code(db, user)
        
        # 发送验证邮件
        await email_service.send_verification_email(
            to_email=user.email,
            username=user.username,
            verification_code=verification_code,
            subject="喵源电竞俱乐部 - 密码重置验证码"
        )
        
        logger.info(f"验证码已发送到用户邮箱: {user.email}")
        return {"msg": "验证码已发送到邮箱"}
        
    except Exception as e:
        logger.error(f"发送验证码过程中发生错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="发送验证码过程中发生错误"
        )

# 发送验证码接口
@router.post("/send-verification-code")
async def send_verification_code(data: SendVerificationCodeRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"发送验证码请求")
    try:
        # 验证邮箱格式
        if not re.match(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", data.email):
            logger.warning(f"发送验证码请求失败: 邮箱格式不正确 {data.email}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请输入有效的电子邮箱地址")

        # 查找用户
        stmt = select(PlatformAccount).where(PlatformAccount.email == data.email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            logger.warning(f"发送验证码请求失败: 邮箱 {data.email} 未注册")
            # 为了安全，即使邮箱不存在也返回成功信息，不泄露用户存在信息
            return {"msg": "验证码邮件已发送，请检查您的邮箱"}

        # 生成验证码并存储
        verification_code = await EmailVerificationManager.generate_and_store_verification_code(db, user)
        
        # 发送验证码邮件，添加重试机制
        max_retries = 2
        email_sent = False
        retry_count = 0
        
        while not email_sent and retry_count < max_retries:
            try:
                email_sent = await email_service.send_verification_email(
                    to_email=user.email,
                    username=user.username,
                    verification_code=verification_code,
                    subject="喵源电竞俱乐部 - 邮箱验证验证码"
                )
                retry_count += 1
                if not email_sent and retry_count < max_retries:
                    logger.warning(f"发送验证码邮件失败，将重试 ({retry_count}/{max_retries}): {user.email}")
                    await asyncio.sleep(1)  # 重试前等待1秒
            except Exception as email_error:
                logger.error(f"发送验证码邮件时发生异常: {str(email_error)}")
                retry_count += 1
                if retry_count < max_retries:
                    logger.warning(f"将重试发送验证码 ({retry_count}/{max_retries}): {user.email}")
                    await asyncio.sleep(1)

        if email_sent:
            logger.info(f"验证码邮件已发送到: {user.email}")
            return {
                "msg": "验证码邮件已发送，请检查您的邮箱",
                "expire_in": 600  # 验证码有效期为10分钟（600秒）
            }
        else:
            logger.error(f"经过多次尝试后，发送验证码邮件仍失败: {user.email}")
            # 提供更友好的错误信息
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="邮件发送服务暂时不可用，请稍后再试或联系客服"
            )

    except ValidationError as ve:
        logger.warning(f"发送验证码请求验证失败: {str(ve)}")
        error_details = []
        for error in ve.errors():
            field = error["loc"][0] if "loc" in error else "未知字段"
            msg = error["msg"]
            error_details.append({"field": field, "message": msg})
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"msg": "请求数据验证失败", "errors": error_details}
        )
    except HTTPException as he:
        # 重新抛出HTTPException，保留原始状态码和错误信息
        raise he
    except Exception as e:
        logger.error(f"发送验证码过程中发生未预期错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="发送验证码时发生错误，请稍后再试"
        )

# 邮箱验证接口
@router.post("/verify-email")
async def verify_email(data: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"邮箱验证请求: 邮箱={data.email}")
    try:
        # 验证邮箱和验证码
        success = await EmailVerificationManager.verify_email(
            db=db,
            email=data.email,
            verification_code=data.verification_code
        )
        
        if success:
            # 获取用户信息
            user = await EmailVerificationManager.get_user_by_email(db, data.email)
            if not user:
                logger.warning(f"邮箱验证成功但用户不存在: 邮箱={data.email}")
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )
            
            # 签发 JWT 令牌
            payload = {"user_id": user.id, "role": user.role}
            token = JWTAuth.create_access_token(payload)
            
            # 更新用户信息：最后登录时间和JWT令牌
            user.last_login = datetime.now()
            user.jwt = token
            await db.commit()
            
            logger.info(f"用户 {user.username} (ID: {user.id}) 邮箱验证成功，已生成并存储JWT令牌")
            return {
                "msg": "邮箱验证成功",
                "username": user.username,
                "user_id": user.id,
                "role": user.role,
                "token": token
            }
        else:
            logger.warning(f"邮箱验证失败: 验证码错误或已过期")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="验证码错误或已过期")

    except ValidationError as ve:
        logger.warning(f"邮箱验证请求验证失败: {str(ve)}")
        # 对于422验证错误，返回详细的字段验证信息
        error_details = []
        for error in ve.errors():
            field = error["loc"][0] if "loc" in error else "未知字段"
            msg = error["msg"]
            error_details.append({"field": field, "message": msg})
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"msg": "请求数据验证失败", "errors": error_details}
        )
    except Exception as e:
        logger.error(f"邮箱验证过程中发生错误: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="邮箱验证过程中发生错误")

# 密码重置接口
@router.post("/reset-password")
async def reset_password(data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    logger.info(f"重置密码请求: 邮箱={data.email}")
    try:
        # 验证请求数据
        data.validate()
        
        # 检查用户是否存在
        stmt = select(PlatformAccount).where(PlatformAccount.email == data.email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.warning(f"用户不存在: 邮箱={data.email}")
            raise HTTPException(status_code=404, detail="用户不存在")
        
        # 验证验证码
        success = await EmailVerificationManager.verify_email(
            db=db,
            email=data.email,
            verification_code=data.verification_code
        )
        
        if not success:
            logger.warning(f"验证码错误: 邮箱={data.email}")
            raise HTTPException(status_code=400, detail="验证码错误或已过期")
        
        # 更新密码
        user.password_hash = hash_password(data.new_password)
        # 清除JWT以强制重新登录
        user.jwt = None
        await db.commit()
        
        logger.info(f"用户密码重置成功: 邮箱={data.email}")
        return {"msg": "密码重置成功，请重新登录"}
        
    except ValueError as ve:
        logger.warning(f"密码验证失败: {str(ve)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        logger.error(f"重置密码过程中发生错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="重置密码过程中发生错误"
        )

# 修改密码接口
@router.post("/change-password")
@require_role(UserRole.USER)
async def change_password(
    request: Request,
    data: ChangePasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"修改密码请求: {request.method}")
    try:
        # 验证请求数据
        data.validate()
        
        # 获取当前用户
        authorization = request.headers.get("Authorization")
        if not authorization:
            logger.warning("缺少授权信息")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="缺少授权信息"
            )
        
        token = authorization.split(" ")[1]
        payload, error = JWTAuth.decode_token(token)
        if error or not payload:
            logger.warning("无效的授权信息")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的授权信息"
            )
        
        user_id = payload.get("user_id")
        user = await get_entity_by_id(db, PlatformAccount, user_id)
        
        if not user:
            logger.warning(f"用户不存在: ID={user_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )
        
        # 验证当前密码
        if not verify_password(data.current_password, user.password_hash):
            logger.warning(f"用户 {user.username} 修改密码失败: 当前密码错误")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="当前密码错误"
            )
        
        # 更新密码
        user.password_hash = hash_password(data.new_password)
        # 清除JWT以强制重新登录
        user.jwt = None
        await db.commit()
        
        logger.info(f"用户 {user.username} (ID: {user_id}) 密码修改成功")
        return {"msg": "密码修改成功，请重新登录"}
        
    except ValueError as ve:
        logger.warning(f"密码验证失败: {str(ve)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        logger.error(f"修改密码过程中发生错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="修改密码过程中发生错误"
        )

