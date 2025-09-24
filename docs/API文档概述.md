# Game Club 后端 API 文档概述

## API 基础信息

### 基础 URL
所有 API 端点都以 `/api` 开头，完整路径格式为：
```
http://服务器地址:端口/api/模块/具体路径
```

### 请求与响应格式
- **请求格式**: JSON
- **响应格式**: JSON
- **字符编码**: UTF-8

### 认证方式
使用 JWT (JSON Web Token) 进行认证，在请求头中添加：
```
Authorization: Bearer {token}
```

## 平台用户接口 (/api/platform)

### 用户注册 - POST /register
创建新用户账户。

**请求参数**:
```json
{
  "username": "用户名",
  "email": "邮箱地址",
  "password": "密码"
}
```

**密码要求**:
- 至少8位字符
- 包含至少一个大写字母
- 包含至少一个小写字母
- 包含至少一个数字
- 包含至少一个特殊字符

**成功响应**:
```json
{
  "msg": "用户注册成功，请查收邮件完成验证",
  "user_id": 用户ID
}
```

### 发送验证码 - POST /send-verification-code
发送邮箱验证码用于邮箱验证或密码重置。

**请求参数**:
```json
{
  "email": "邮箱地址"
}
```

**成功响应**:
```json
{
  "msg": "验证码已发送，请查收邮件"
}
```

### 验证邮箱 - POST /verify-email
验证用户邮箱。

**请求参数**:
```json
{
  "email": "邮箱地址",
  "verification_code": "验证码"
}
```

**成功响应**:
```json
{
  "msg": "邮箱验证成功"
}
```

### 用户登录 - POST /login
用户登录并获取 JWT 令牌。

**请求参数**:
```json
{
  "email": "邮箱地址或用户名",
  "password": "密码"
}
```

**成功响应**:
```json
{
  "msg": "登录成功",
  "username": "用户名",
  "user_id": 用户ID,
  "role": "用户角色",
  "token": "JWT令牌"
}
```

### 用户登出 - POST /logout
用户登出，清除当前会话。

**需要认证**: 是

**成功响应**:
```json
{
  "msg": "登出成功"
}
```

### 获取用户信息 - POST /info
获取当前登录用户的详细信息。

**需要认证**: 是

**成功响应**:
```json
{
  "id": 用户ID,
  "username": "用户名",
  "email": "邮箱地址",
  "role": "用户角色",
  "status": "账户状态",
  "created_at": "创建时间",
  "last_login": "最后登录时间",
  "is_verified": 是否验证邮箱
}
```

### 忘记密码 - POST /forgot-password
请求密码重置邮件。

**请求参数**:
```json
{
  "email": "注册时使用的邮箱地址"
}
```

**成功响应**:
```json
{
  "msg": "重置密码邮件已发送，请检查您的邮箱"
}
```

### 重置密码 - POST /reset-password
使用验证码重置密码。

**请求参数**:
```json
{
  "email": "邮箱地址",
  "verification_code": "验证码",
  "new_password": "新密码"
}
```

**成功响应**:
```json
{
  "msg": "密码重置成功，请重新登录"
}
```

### 修改密码 - POST /change-password
登录状态下修改密码。

**需要认证**: 是

**请求参数**:
```json
{
  "current_password": "当前密码",
  "new_password": "新密码"
}
```

**成功响应**:
```json
{
  "msg": "密码修改成功，请重新登录"
}
```

### 账户注销 - DELETE /delete-account
注销当前登录用户的账户。

**需要认证**: 是

**成功响应**:
```json
{
  "msg": "账户已成功注销"
}
```

## 游戏账户接口 (/api/game)

### 绑定游戏账户 - POST /account/bind
绑定新的游戏账户到用户。

**需要认证**: 是

**请求参数**:
```json
{
  "game_platform": "游戏平台",
  "uid": "游戏ID",
  "nickname": "游戏昵称"
}
```

**成功响应**:
```json
{
  "msg": "游戏账户绑定成功",
  "game_account_id": 游戏账户ID
}
```

### 获取游戏账户列表 - GET /account/list
获取当前用户绑定的所有游戏账户。

**需要认证**: 是

**成功响应**:
```json
{
  "game_accounts": [
    {
      "id": 游戏账户ID,
      "game_platform": "游戏平台",
      "uid": "游戏ID",
      "nickname": "游戏昵称",
      "created_at": "绑定时间",
      "last_updated": "最后更新时间"
    }
  ]
}
```

### 更新游戏账户 - PUT /account/update/{id}
更新已绑定游戏账户的信息。

**需要认证**: 是

**请求参数**:
```json
{
  "nickname": "新的游戏昵称"
}
```

**成功响应**:
```json
{
  "msg": "游戏账户更新成功"
}
```

### 解绑游戏账户 - DELETE /account/unbind/{id}
解除游戏账户绑定。

**需要认证**: 是

**成功响应**:
```json
{
  "msg": "游戏账户解绑成功"
}
```

## 订单接口 (/api/order)

### 创建订单 - POST /create
创建新的游戏服务订单。

**需要认证**: 是

**请求参数**:
```json
{
  "game_account_id": 游戏账户ID,
  "order_type": "订单类型",
  "description": "订单描述",
  "budget": 预算金额,
  "deadline": "截止日期"
}
```

**成功响应**:
```json
{
  "msg": "订单创建成功",
  "order_id": 订单ID
}
```

### 获取订单列表 - GET /list
获取当前用户的订单列表。

**需要认证**: 是

**查询参数**:
- `status`: 订单状态过滤
- `page`: 页码
- `page_size`: 每页数量

**成功响应**:
```json
{
  "orders": [
    {
      "id": 订单ID,
      "game_account_id": 游戏账户ID,
      "order_type": "订单类型",
      "status": "订单状态",
      "budget": 预算金额,
      "created_at": "创建时间",
      "updated_at": "更新时间"
    }
  ],
  "total": 总数量,
  "page": 当前页码,
  "page_size": 每页数量
}
```

### 获取订单详情 - GET /detail/{id}
获取指定订单的详细信息。

**需要认证**: 是

**成功响应**:
```json
{
  "id": 订单ID,
  "game_account_id": 游戏账户ID,
  "game_platform": "游戏平台",
  "game_uid": "游戏ID",
  "order_type": "订单类型",
  "description": "订单描述",
  "budget": 预算金额,
  "status": "订单状态",
  "worker_id": 打手ID,
  "created_at": "创建时间",
  "updated_at": "更新时间",
  "deadline": "截止日期"
}
```

## 错误码参考

### 常见HTTP状态码

- **200 OK**: 请求成功
- **400 Bad Request**: 请求参数错误
- **401 Unauthorized**: 未授权，需要登录
- **403 Forbidden**: 禁止访问，权限不足
- **404 Not Found**: 资源不存在
- **409 Conflict**: 资源冲突
- **422 Unprocessable Entity**: 请求格式正确但语义错误
- **500 Internal Server Error**: 服务器内部错误

### 自定义错误信息

每个错误响应通常包含 `detail` 字段，提供详细的错误描述：

```json
{
  "detail": "错误描述信息"
}
```

## API调用示例

### Python 示例

```python
import requests
import json

# 登录获取令牌
def login():
    url = "http://localhost:8000/api/platform/login"
    data = {
        "email": "user@example.com",
        "password": "Password@123"
    }
    response = requests.post(url, json=data)
    if response.status_code == 200:
        return response.json().get("token")
    return None

# 使用令牌调用需要认证的API
def get_user_info(token):
    url = "http://localhost:8000/api/platform/info"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    response = requests.post(url, headers=headers)
    if response.status_code == 200:
        return response.json()
    return None
```

### JavaScript 示例

```javascript
// 登录获取令牌
async function login() {
  const response = await fetch('http://localhost:8000/api/platform/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      email: 'user@example.com',
      password: 'Password@123'
    })
  });
  
  if (response.ok) {
    const data = await response.json();
    return data.token;
  }
  return null;
}

// 使用令牌调用需要认证的API
async function getUserInfo(token) {
  const response = await fetch('http://localhost:8000/api/platform/info', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    }
  });
  
  if (response.ok) {
    return await response.json();
  }
  return null;
}
```