# 🎮 Game Club 游戏服务平台后端服务

<div align="center">
  <img src="https://via.placeholder.com/150" alt="Game Club Logo" width="100" height="100">
  <p align="center" style="margin-top: 10px;">
    <strong>专业连接游戏玩家与服务提供者的一站式解决方案</strong>
  </p>
  <div align="center" style="margin-top: 10px;">
    <a href="#项目简介"><img src="https://img.shields.io/badge/项目简介-了解更多-blue"></a>
    <a href="#功能特性"><img src="https://img.shields.io/badge/功能特性-查看详情-green"></a>
    <a href="#技术栈"><img src="https://img.shields.io/badge/技术栈-探索架构-purple"></a>
    <a href="#快速开始"><img src="https://img.shields.io/badge/快速开始-立即部署-orange"></a>
  </div>
</div>

## 1. 项目简介

<div style="background-color: #f5f5f5; padding: 20px; border-radius: 10px; margin: 20px 0;">
  <p style="font-size: 16px;">Game Club 是一个专业的游戏服务平台，致力于连接游戏玩家与服务提供者，提供代练（代肝）、陪玩和游戏护航等全方位游戏服务解决方案。本项目是该平台的核心后端 API 服务器，采用现代化的技术栈构建，为前端应用提供稳定、高效、安全的接口服务。</p>
</div>

### 平台价值主张

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 15px; margin: 20px 0;">
  <div style="background-color: #e3f2fd; padding: 15px; border-radius: 8px; border-left: 4px solid #1976d2;">
    <div style="font-size: 24px; margin-bottom: 10px;">⚡</div>
    <h4>高效匹配</h4>
    <p>精准连接有服务需求的玩家和具备专业技能的服务提供者，实现快速对接。</p>
  </div>
  <div style="background-color: #e8f5e9; padding: 15px; border-radius: 8px; border-left: 4px solid #388e3c;">
    <div style="font-size: 24px; margin-bottom: 10px;">🛡️</div>
    <h4>安全保障</h4>
    <p>多重安全机制确保交易过程和账户信息安全，让用户交易无后顾之忧。</p>
  </div>
  <div style="background-color: #fff3e0; padding: 15px; border-radius: 8px; border-left: 4px solid #f57c00;">
    <div style="font-size: 24px; margin-bottom: 10px;">📱</div>
    <h4>便捷管理</h4>
    <p>完整的订单流程和用户管理系统，简化平台运营，提升用户体验。</p>
  </div>
  <div style="background-color: #f3e5f5; padding: 15px; border-radius: 8px; border-left: 4px solid #7b1fa2;">
    <div style="font-size: 24px; margin-bottom: 10px;">🔄</div>
    <h4>可扩展性</h4>
    <p>模块化架构设计，便于功能扩展和维护，快速响应业务需求变化。</p>
  </div>
</div>

### 目标用户

<div style="display: flex; flex-wrap: wrap; gap: 15px; margin: 20px 0;">
  <div style="flex: 1; min-width: 250px; background-color: #e3f2fd; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <div style="font-size: 24px; margin-bottom: 10px;">🎯</div>
    <h4>游戏玩家</h4>
    <p>寻求游戏代练、陪玩或护航服务的用户，希望提升游戏体验但缺乏时间或技能。</p>
  </div>
  <div style="flex: 1; min-width: 250px; background-color: #e8f5e9; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <div style="font-size: 24px; margin-bottom: 10px;">🎮</div>
    <h4>游戏服务提供者（打手）</h4>
    <p>具备专业游戏技能，希望通过平台接单，将游戏特长转化为收益的用户。</p>
  </div>
  <div style="flex: 1; min-width: 250px; background-color: #fff3e0; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
    <div style="font-size: 24px; margin-bottom: 10px;">👨‍💼</div>
    <h4>平台管理员</h4>
    <p>负责平台运营、用户管理和数据分析的管理人员，确保平台正常有序运行。</p>
  </div>
</div>

## 2. 功能特性

### 🏠 平台核心功能

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin: 20px 0;">
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fafafa; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">👤</div>
    <h4>用户认证系统</h4>
    <p>实现邮箱注册、密码登录、JWT令牌认证、邮箱验证、密码重置等完整认证流程，支持多级用户角色管理。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fafafa; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">🎮</div>
    <h4>游戏账户管理</h4>
    <p>支持多种游戏平台（Steam、QQ、WeChat等）的账户绑定、信息查询、更新和解绑功能。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fafafa; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">📋</div>
    <h4>订单系统</h4>
    <p>提供订单创建、状态追踪、支付集成、取消退款等全生命周期管理，支持多种订单类型。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fafafa; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">🛠️</div>
    <h4>打手服务</h4>
    <p>完整的打手申请流程、资格审核、订单接单、进度更新和结算管理。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fafafa; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">⚙️</div>
    <h4>管理后台</h4>
    <p>全面的用户管理、订单监控、数据统计和系统配置功能。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fafafa; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">📧</div>
    <h4>邮件服务</h4>
    <p>自动化的邮箱验证、密码重置、订单通知等邮件发送功能。</p>
  </div>
</div>

### 🛡️ 安全特性

<div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
  <ul style="list-style-type: none; padding-left: 0;">
    <li style="margin-bottom: 10px;"><span style="font-size: 18px;">🔐</span> <strong>JWT身份验证与授权</strong>：支持基于JSON Web Token的用户认证和权限控制（当前为演示版本）</li>
    <li style="margin-bottom: 10px;"><span style="font-size: 18px;">🔑</span> <strong>密码加密存储</strong>：实现密码复杂度验证和安全存储机制（当前为演示版本）</li>
    <li style="margin-bottom: 10px;"><span style="font-size: 18px;">👁️</span> <strong>权限访问控制</strong>：基于角色的访问控制(RBAC)机制，精细控制API访问权限</li>
    <li style="margin-bottom: 10px;"><span style="font-size: 18px;">🛡️</span> <strong>输入验证与过滤</strong>：全面的请求参数验证和输入过滤，防止SQL注入和XSS攻击</li>
    <li style="margin-bottom: 10px;"><span style="font-size: 18px;">📝</span> <strong>操作日志记录</strong>：关键操作和异常情况的详细日志记录，便于安全审计和问题排查</li>
  </ul>
</div>

### 📊 系统管理

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin: 20px 0;">
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #e3f2fd; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">📈</div>
    <h4>数据统计与分析</h4>
    <p>提供用户增长、订单量、收入等关键业务指标的统计分析，辅助运营决策。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #e3f2fd; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">📋</div>
    <h4>操作日志记录</h4>
    <p>详细记录系统操作、异常情况和安全事件，支持日志查询和分析，便于审计。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #e3f2fd; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">🔧</div>
    <h4>异常处理与恢复</h4>
    <p>完善的异常捕获和处理机制，确保系统稳定性和可靠性，快速恢复服务。</p>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #e3f2fd; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <div style="font-size: 24px; margin-bottom: 10px;">⚙️</div>
    <h4>配置管理</h4>
    <p>支持通过环境变量和配置文件进行系统参数配置，便于不同环境部署和管理。</p>
  </div>
</div>

## 3. 技术栈

<div style="overflow-x: auto; margin: 20px 0;">
  <table style="width: 100%; border-collapse: collapse; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <thead>
      <tr style="background-color: #f2f2f2;">
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">类别</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">技术/框架</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">版本</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">用途</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">图标</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>后端框架</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">FastAPI</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">v0.115.12</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">高性能异步Web框架，提供API路由和自动文档生成</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">⚡</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>编程语言</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">Python</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">3.13+</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">主要开发语言，支持异步编程</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🐍</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>数据库</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">SQLite</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">开发环境数据库，轻量级文件数据库</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🗄️</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>生产数据库推荐</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">PostgreSQL/MySQL</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">生产环境推荐使用的关系型数据库</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🏭</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>ORM</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">SQLModel</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">v0.0.24</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">基于SQLAlchemy和Pydantic的现代化ORM框架</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🔗</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>认证方案</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">JWT (JSON Web Token)</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">用户身份认证和授权</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🔐</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>异步支持</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">Python async/await</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">实现非阻塞I/O操作，提高系统吞吐量</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">⚡</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>邮件服务</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">SMTP (aiosmtplib)</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">异步邮件发送服务</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">📧</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>API文档</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">Swagger UI/ReDoc</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">自动生成交互式API文档</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">📚</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>依赖管理</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">pip + requirements.txt</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">-</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">项目依赖包管理</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">📦</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>开发工具</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">Uvicorn</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">v0.34.2</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">ASGI服务器，用于本地开发和调试</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🚀</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>配置管理</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">python-dotenv</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">v1.1.0</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">环境变量管理</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">⚙️</td>
      </tr>
    </tbody>
  </table>
</div>

## 4. 项目结构

### 4.1 目录组织

```
houduan/
├── app/                  # 主应用目录，包含所有源代码
│   ├── __init__.py       # 包初始化文件，定义版本号
│   ├── main.py           # 应用入口点，配置应用实例和中间件
│   ├── database/         # 数据库相关模块
│   │   ├── __init__.py   # 数据库模块初始化
│   │   ├── modal.py      # SQLModel数据模型定义
│   │   └── sql.py        # 数据库连接、会话管理和基础操作函数
│   ├── email/            # 邮件服务模块
│   │   ├── __init__.py   # 邮件模块初始化
│   │   ├── config.py     # 邮件服务配置类
│   │   ├── service.py    # 异步邮件发送服务实现
│   │   └── verification.py # 邮箱验证管理功能
│   ├── middlewares/      # 自定义中间件
│   │   ├── __init__.py   # 中间件模块初始化
│   │   ├── jwt.py        # JWT认证中间件
│   │   └── verification.py # 权限验证中间件
│   ├── routers/          # API路由模块，按功能分组
│   │   ├── __init__.py   # 路由模块初始化，聚合所有路由器
│   │   ├── admin.py      # 管理员相关API端点
│   │   ├── error.py      # 错误处理和错误码定义
│   │   ├── game.py       # 游戏账户相关API端点
│   │   ├── order.py      # 订单相关API端点
│   │   ├── platform.py   # 平台用户相关API端点
│   │   └── worker.py     # 打手相关API端点
│   └── utils/            # 工具函数库
│       ├── __init__.py   # 工具模块初始化
│       └── password.py   # 密码加密和解密工具函数
├── data/                 # 数据库文件存储目录
│   └── app.db            # SQLite数据库文件
├── docs/                 # 项目文档目录
│   ├── README.md         # 文档索引
│   ├── API文档概述.md     # API详细文档
│   ├── 快速入门指南.md     # 项目快速启动指南
│   ├── 开发指南.md       # 开发人员指南
│   ├── 常见问题解答.md     # FAQ文档
│   └── 邮件服务指南.md     # 邮件服务配置和使用指南
├── requirements.txt      # 项目依赖清单
├── pyproject.toml        # 项目配置文件
├── .gitignore            # Git忽略规则配置
├── start_backend.bat     # Windows平台启动脚本
└── README.md             # 项目主说明文档
```

### 4.2 模块职责说明

<div style="overflow-x: auto; margin: 20px 0;">
  <table style="width: 100%; border-collapse: collapse; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <thead>
      <tr style="background-color: #f2f2f2;">
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">模块</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">主要职责</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">文件位置</th>
        <th style="padding: 12px; text-align: left; border-bottom: 1px solid #ddd;">图标</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>应用程序入口</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">FastAPI应用初始化、中间件配置、路由注册和服务器启动</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">app/main.py</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🚪</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>数据库操作</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">数据库连接、会话管理和数据模型定义，提供基础CRUD操作</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">app/database/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🗄️</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>邮件服务</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">提供异步邮件发送、模板渲染和邮箱验证功能</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">app/email/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">📧</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>认证中间件</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">实现认证、授权和请求验证等横切关注点</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">app/middlewares/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🔐</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>API路由</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">按功能模块组织API端点，处理HTTP请求和响应</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">app/routers/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🌐</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>工具函数</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">提供通用工具函数，如密码处理、日期格式化等</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">app/utils/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">🧰</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>数据存储</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">存储SQLite数据库文件</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">data/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">💾</td>
      </tr>
      <tr>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;"><strong>项目文档</strong></td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">包含项目各类文档，帮助开发者和用户理解和使用系统</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">docs/</td>
        <td style="padding: 12px; border-bottom: 1px solid #ddd;">📚</td>
      </tr>
    </tbody>
  </table>
</div>

## 5. 快速开始

### 5.1 环境准备

<div style="background-color: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
  <h3 style="display: inline; margin-right: 10px;">🚀 开始部署</h3>
  <p>按照以下步骤快速部署和运行项目：</p>

  <div style="margin-top: 15px;">
    <h4 style="display: inline; margin-right: 10px;">1️⃣ 安装Python</h4>
    <p>确保安装了Python 3.13或更高版本</p>
    <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;">
      # 检查Python版本
      python --version
    </pre>
  </div>

  <div style="margin-top: 15px;">
    <h4 style="display: inline; margin-right: 10px;">2️⃣ 克隆项目代码</h4>
    <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;">
      git clone [项目仓库地址]
      cd houduan
    </pre>
  </div>

  <div style="margin-top: 15px;">
    <h4 style="display: inline; margin-right: 10px;">3️⃣ 创建虚拟环境 (推荐)</h4>
    <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;">
      # Windows系统
      python -m venv .venv
      .venv\Scripts\activate
      
      # Linux/Mac系统
      python3 -m venv .venv
      source .venv/bin/activate
    </pre>
  </div>

  <div style="margin-top: 15px;">
    <h4 style="display: inline; margin-right: 10px;">4️⃣ 安装依赖包</h4>
    <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;">
      pip install -r requirements.txt
    </pre>
  </div>
</div>

### 5.2 环境配置

<div style="background-color: #e8f5e9; padding: 20px; border-radius: 10px; margin: 20px 0;">
  <h3 style="display: inline; margin-right: 10px;">⚙️ 环境配置</h3>
  <p>创建<code>.env</code>文件，根据需要配置以下环境变量（示例配置）：</p>

  <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;">
# JWT 配置
JWT_SECRET=your_secure_secret_key  # 必须设置，建议使用随机生成的强密钥（当前为演示版本）
JWT_EXPIRE_MINUTES=60              # JWT令牌有效期，单位为分钟

# CORS 配置
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173  # 允许的前端域名

# 数据库配置
DATABASE_URL=sqlite+aiosqlite:///data/app.db  # SQLite数据库路径
SQLALCHEMY_ECHO=False  # 是否打印SQL查询日志（开发环境可设为True）

# 邮件服务配置
SMTP_SERVER=smtp.qq.com       # SMTP服务器地址
SMTP_PORT=465                 # SMTP服务器端口
SMTP_USERNAME=your_email@qq.com  # 发件人邮箱
SMTP_PASSWORD=your_email_password_or_auth_code  # 邮箱密码或授权码
SMTP_USE_TLS=True             # 是否使用TLS加密
SMTP_USE_SSL=True             # 是否使用SSL加密
SENDER_NAME=Game Club           # 邮件显示的发件人名称
SENDER_EMAIL=your_email@qq.com  # 实际发件人邮箱

# 日志配置
LOG_LEVEL=INFO  # 日志级别：DEBUG, INFO, WARNING, ERROR, CRITICAL
  </pre>

  > ⚠️ <strong>注意</strong>: 生产环境中，请确保JWT_SECRET、SMTP_PASSWORD等敏感信息妥善保管，不要提交到代码仓库。当前实现为演示版本，生产环境需使用完整的安全机制。
</div>

### 5.3 启动服务器

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #fff3e0; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <h4>🚀 使用启动脚本</h4>
    <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 10px; border-radius: 5px; overflow-x: auto;">
# Windows系统
start_backend.bat

# Linux/Mac系统
chmod +x start_backend.sh
./start_backend.sh
    </pre>
  </div>
  <div style="border: 1px solid #ddd; border-radius: 8px; padding: 15px; background-color: #e8f5e9; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
    <h4>🔧 手动启动</h4>
    <pre style="background-color: #2d2d2d; color: #f8f8f2; padding: 10px; border-radius: 5px; overflow-x: auto;">
uvicorn app.main:app --reload --port 8000
    </pre>
    <p style="margin-top: 10px; font-size: 14px;"><strong>参数说明:</strong></p>
    <ul style="margin-top: 5px; padding-left: 20px; font-size: 14px;">
      <li><code>--reload</code>: 开发模式下启用自动重载，代码修改后自动重启服务器</li>
      <li><code>--port 8000</code>: 指定服务器端口为8000</li>
    </ul>
  </div>
</div>

### 5.4 访问服务

服务器启动后，可访问以下地址：
- **API文档 (Swagger UI)**: http://localhost:8000/docs - 交互式API文档，可直接测试接口
- **替代文档 (ReDoc)**: http://localhost:8000/redoc - 更简洁的API文档视图
- **根路径**: http://localhost:8000/ - 服务器状态检查

## 6. API 端点详细说明

### 6.1 平台用户接口 (/api/platform)

#### 用户注册
- **路径**: `POST /api/platform/register`
- **功能**: 创建新的平台用户账户
- **请求体**: 
  ```json
  {
    "email": "user@example.com",
    "password": "Password123!",
    "nickname": "游戏玩家"
  }
  ```
- **响应**: 
  - 成功: `201 Created`，返回用户ID和验证邮件发送状态
  - 失败: 错误信息（如邮箱已注册、密码不满足要求等）

#### 邮箱验证
- **路径**: `POST /api/platform/verify-email`
- **功能**: 验证用户邮箱地址
- **请求体**: 
  ```json
  {
    "email": "user@example.com",
    "verification_code": "123456"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，邮箱验证成功
  - 失败: 错误信息（如验证码无效或已过期）

#### 用户登录
- **路径**: `POST /api/platform/login`
- **功能**: 用户身份认证并获取JWT令牌
- **请求体**: 
  ```json
  {
    "email": "user@example.com",
    "password": "Password123!"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，返回JWT令牌和用户信息
  - 失败: 错误信息（如认证失败、邮箱未验证等）

#### 获取用户信息
- **路径**: `POST /api/platform/info`
- **功能**: 获取当前登录用户的详细信息
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **响应**: 
  - 成功: `200 OK`，返回用户详细信息
  - 失败: 错误信息（如未授权）

#### 忘记密码
- **路径**: `POST /api/platform/forgot-password`
- **功能**: 发送密码重置邮件
- **请求体**: 
  ```json
  {
    "email": "user@example.com"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，密码重置邮件发送成功
  - 失败: 错误信息（如邮箱不存在）

#### 重置密码
- **路径**: `POST /api/platform/reset-password`
- **功能**: 使用验证码重置用户密码
- **请求体**: 
  ```json
  {
    "email": "user@example.com",
    "verification_code": "123456",
    "new_password": "NewPassword123!"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，密码重置成功
  - 失败: 错误信息（如验证码无效、新密码不满足要求等）

### 6.2 游戏账户接口 (/api/game)

#### 绑定游戏账户
- **路径**: `POST /api/game/account/bind`
- **功能**: 绑定用户的游戏账户到平台
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **请求体**: 
  ```json
  {
    "platform_type": "STEAM",
    "game_id": "123456789",
    "nickname": "游戏昵称",
    "device_type": "PC"
  }
  ```
- **响应**: 
  - 成功: `201 Created`，返回绑定的游戏账户信息
  - 失败: 错误信息（如账户已被绑定、参数无效等）

#### 获取游戏账户列表
- **路径**: `GET /api/game/account/list`
- **功能**: 获取当前用户绑定的所有游戏账户
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **查询参数**: 
  - `platform_type` (可选): 筛选特定游戏平台的账户
- **响应**: 
  - 成功: `200 OK`，返回游戏账户列表
  - 失败: 错误信息（如未授权）

#### 解绑游戏账户
- **路径**: `DELETE /api/game/account/unbind/{id}`
- **功能**: 解绑指定的游戏账户
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **路径参数**: `id` - 游戏账户ID
- **响应**: 
  - 成功: `200 OK`，账户解绑成功
  - 失败: 错误信息（如账户不存在、无权限等）

### 6.3 订单接口 (/api/order)

#### 创建订单
- **路径**: `POST /api/order/create`
- **功能**: 创建新的游戏服务订单
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **请求体**: 
  ```json
  {
    "game_account_id": 1,
    "order_type": "level_up",
    "title": "王者荣耀代练",
    "description": "从钻石段位升到星耀段位",
    "price": 100.00,
    "start_level": 10,
    "target_level": 15,
    "items": [],
    "achievements": []
  }
  ```
- **响应**: 
  - 成功: `201 Created`，返回订单详情
  - 失败: 错误信息（如参数无效、余额不足等）

#### 获取订单列表
- **路径**: `GET /api/order/list`
- **功能**: 获取用户的订单列表
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **查询参数**: 
  - `status` (可选): 订单状态筛选
  - `page` (可选，默认1): 页码
  - `page_size` (可选，默认10): 每页数量
- **响应**: 
  - 成功: `200 OK`，返回订单列表和分页信息
  - 失败: 错误信息（如未授权）

#### 获取订单详情
- **路径**: `GET /api/order/detail/{id}`
- **功能**: 获取指定订单的详细信息
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **路径参数**: `id` - 订单ID
- **响应**: 
  - 成功: `200 OK`，返回订单详细信息
  - 失败: 错误信息（如订单不存在、无权限等）

#### 取消订单
- **路径**: `POST /api/order/cancel/{id}`
- **功能**: 取消指定的订单
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **路径参数**: `id` - 订单ID
- **响应**: 
  - 成功: `200 OK`，订单取消成功
  - 失败: 错误信息（如订单状态不允许取消、无权限等）

### 6.4 打手接口 (/api/worker)

#### 申请成为打手
- **路径**: `POST /api/worker/apply`
- **功能**: 用户申请成为游戏服务提供者（打手）
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **请求体**: 
  ```json
  {
    "experience": "5年王者荣耀游戏经验，曾达到王者段位",
    "preferred_games": ["王者荣耀", "英雄联盟"]
  }
  ```
- **响应**: 
  - 成功: `201 Created`，申请提交成功，等待审核
  - 失败: 错误信息（如已提交申请、参数无效等）

#### 获取可用订单
- **路径**: `GET /api/worker/orders/available`
- **功能**: 打手获取可接取的订单列表
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **查询参数**: 
  - `game_type` (可选): 游戏类型筛选
  - `page` (可选，默认1): 页码
  - `page_size` (可选，默认10): 每页数量
- **响应**: 
  - 成功: `200 OK`，返回可用订单列表
  - 失败: 错误信息（如未授权、不是打手等）

#### 接受订单
- **路径**: `POST /api/worker/order/accept/{id}`
- **功能**: 打手接受指定的订单
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **路径参数**: `id` - 订单ID
- **响应**: 
  - 成功: `200 OK`，订单接受成功
  - 失败: 错误信息（如订单已被接受、无权限等）

#### 完成订单
- **路径**: `POST /api/worker/order/complete/{id}`
- **功能**: 打手标记订单为已完成
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **路径参数**: `id` - 订单ID
- **请求体**: 
  ```json
  {
    "completion_notes": "已成功完成代练任务，达到目标段位"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，订单已标记为完成，等待用户确认
  - 失败: 错误信息（如订单状态不允许完成、无权限等）

### 6.5 管理员接口 (/api/admin)

> **注意**: 所有管理员接口需要ADMIN角色权限

#### 获取用户列表
- **路径**: `GET /api/admin/user/list`
- **功能**: 获取所有用户列表，支持筛选和分页
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **查询参数**: 
  - `role` (可选): 用户角色筛选
  - `email` (可选): 邮箱模糊搜索
  - `page` (可选，默认1): 页码
  - `page_size` (可选，默认10): 每页数量
- **响应**: 
  - 成功: `200 OK`，返回用户列表和分页信息
  - 失败: 错误信息（如未授权、无管理员权限等）

#### 修改用户角色
- **路径**: `PUT /api/admin/user/role/{id}`
- **功能**: 修改指定用户的角色
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **路径参数**: `id` - 用户ID
- **请求体**: 
  ```json
  {
    "role": "WORKER"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，用户角色已更新
  - 失败: 错误信息（如用户不存在、无权限等）

#### 审核打手申请
- **路径**: `POST /api/admin/worker/apply/review`
- **功能**: 审核用户的打手申请
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **请求体**: 
  ```json
  {
    "application_id": 1,
    "status": "approved",
    "admin_notes": "审核通过，具备打手资格"
  }
  ```
- **响应**: 
  - 成功: `200 OK`，申请已处理
  - 失败: 错误信息（如申请不存在、无权限等）

#### 获取数据统计
- **路径**: `GET /api/admin/dashboard/stats`
- **功能**: 获取平台运营数据统计
- **请求头**: `Authorization: Bearer {JWT令牌}`
- **查询参数**: 
  - `start_date` (可选): 开始日期
  - `end_date` (可选): 结束日期
- **响应**: 
  - 成功: `200 OK`，返回用户增长、订单量、收入等统计数据
  - 失败: 错误信息（如未授权、无管理员权限等）

## 7. 常见错误与解决方案 🛠️

### 7.1 认证相关错误 🔑

#### 401 Unauthorized - 未授权
🔴 **错误信息**: `"detail": "当前登录的账户未注册，请前往注册页面注册账户"`
- **可能原因**: 用户输入的邮箱或密码错误，或账户不存在
- **解决方案**: 确认账户是否已注册，并检查凭据是否正确

🔴 **错误信息**: `"detail": "您的邮箱尚未验证，请先完成邮箱验证"`
- **可能原因**: 用户已注册但尚未验证邮箱
- **解决方案**: 检查注册邮箱，点击验证链接或使用验证码完成验证

🔴 **错误信息**: `"detail": "Invalid authentication credentials"`
- **可能原因**: JWT令牌无效、过期或未提供
- **解决方案**: 重新登录获取新的令牌，并确保在请求头中正确包含令牌

#### 403 Forbidden - 权限不足
🚫 **错误信息**: `"detail": "权限不足，需要ADMIN角色"`
- **可能原因**: 用户尝试访问需要更高权限的资源
- **解决方案**: 确认用户是否具备所需角色权限，或联系管理员提升权限

#### 422 Unprocessable Content - 请求格式正确但包含语义错误
⚠️ **错误场景**: 常见于表单提交、注册、登录等操作
- **可能原因**: 请求参数格式正确，但内容不符合业务规则要求
- **解决方案**: 仔细检查错误信息中指明的字段，确保符合要求（如邮箱格式、密码复杂度等）

### 7.2 参数验证错误 📋

#### 400 Bad Request - 请求错误
- **密码相关错误**: 
  - `"detail": "密码长度至少为8位"`
  - `"detail": "密码必须包含至少一个小写字母"`
  - `"detail": "密码必须包含至少一个大写字母"`
  - `"detail": "密码必须包含至少一个数字"`
  - `"detail": "密码必须包含至少一个特殊字符"`
  - **解决方案**: 确保密码满足系统要求的复杂度

- **游戏账户相关错误**: 
  - `"detail": "uid字段长度5小于最小要求6"`
  - `"detail": "nickname字段长度1小于最小要求2"`
  - `"detail": "nickname字段长度51大于最大要求50"`
  - **解决方案**: 确保游戏账户信息满足长度和格式要求

- **其他业务逻辑错误**: 
  - `"detail": "该游戏账户已被绑定"`
  - `"detail": "订单状态不允许此操作"`
  - **解决方案**: 根据具体错误信息调整操作或联系客服

### 7.3 服务器错误 ⚠️

#### 500 Internal Server Error - 服务器内部错误
🔧 **错误信息**: `"detail": "服务器内部错误，请稍后重试"` 或其他具体错误信息
- **可能原因**: 服务器处理过程中出现未预期的异常
- **解决方案**: 
  1. 检查请求参数是否正确
  2. 稍后重试
  3. 如果问题持续存在，联系管理员并提供错误发生的时间和操作步骤

## 8. 数据模型设计 📊

### 8.1 核心数据模型 🏗️

#### 平台账户 (PlatformAccount)
👤 **平台用户的基本信息和认证数据，是系统的核心实体之一。**

| 字段名 | 类型 | 描述 | 约束 |
|-------|------|------|------|
| id | Integer | 用户唯一ID | 主键，自增 |
| email | String | 邮箱地址 | 唯一，必填 |
| password_hash | String | 密码哈希值 | 必填，加密存储 |
| nickname | String | 用户昵称 | 长度2-50，必填 |
| role | String | 用户角色 | 默认USER，可选USER/WORKER/ADMIN |
| is_verified | Boolean | 邮箱验证状态 | 默认False |
| created_at | DateTime | 创建时间 | 默认当前时间 |
| updated_at | DateTime | 更新时间 | 自动更新 |
| last_login_at | DateTime | 最后登录时间 | 可选 |

**关系**: 
- 一对多：PlatformAccount -> GameAccount (一个用户可以绑定多个游戏账户)
- 一对多：PlatformAccount -> Order (一个用户可以创建多个订单)
- 一对多：PlatformAccount -> WorkerApplication (一个用户可以提交一个打手申请)

#### 游戏账户 (GameAccount)
🎮 **用户在各游戏平台的账户信息，用于订单服务。**

| 字段名 | 类型 | 描述 | 约束 |
|-------|------|------|------|
| id | Integer | 游戏账户唯一ID | 主键，自增 |
| user_id | Integer | 所属平台用户ID | 外键，必填 |
| platform_type | String | 游戏平台类型 | 如STEAM/QQ/WECHAT，必填 |
| game_id | String | 游戏内ID/UID | 长度6-50，必填 |
| nickname | String | 游戏昵称 | 长度2-50，必填 |
| device_type | String | 设备类型 | 如PC/MOBILE，可选 |
| created_at | DateTime | 创建时间 | 默认当前时间 |
| updated_at | DateTime | 更新时间 | 自动更新 |

**关系**: 
- 多对一：GameAccount -> PlatformAccount
- 一对多：GameAccount -> Order

#### 订单 (Order)
📝 **游戏服务订单信息，记录服务需求、状态和交易详情。**

| 字段名 | 类型 | 描述 | 约束 |
|-------|------|------|------|
| id | Integer | 订单唯一ID | 主键，自增 |
| user_id | Integer | 下单用户ID | 外键，必填 |
| game_account_id | Integer | 游戏账户ID | 外键，必填 |
| worker_id | Integer | 接单打手ID | 外键，可选 |
| order_type | String | 订单类型 | 如LEVEL_UP/ITEM_COLLECT，必填 |
| status | String | 订单状态 | 如PENDING_PAYMENT/ACCEPTED/COMPLETED，必填 |
| title | String | 订单标题 | 长度1-100，必填 |
| description | String | 订单描述 | 长度1-500，必填 |
| price | Float | 订单价格 | 大于等于0，必填 |
| start_level | Integer | 开始等级 | 游戏代练相关，可选 |
| target_level | Integer | 目标等级 | 游戏代练相关，可选 |
| items | Array[String] | 需要收集的物品列表 | 游戏物品收集相关，可选 |
| achievements | Array[String] | 需要完成的成就列表 | 游戏成就相关，可选 |
| started_at | DateTime | 订单开始时间 | 可选 |
| completed_at | DateTime | 订单完成时间 | 可选 |
| payment_info | JSON | 支付信息 | 可选 |
| notes | String | 用户备注 | 长度0-500，可选 |
| worker_notes | String | 打手备注 | 长度0-500，可选 |
| created_at | DateTime | 创建时间 | 默认当前时间 |
| updated_at | DateTime | 更新时间 | 自动更新 |

**关系**: 
- 多对一：Order -> PlatformAccount (用户)
- 多对一：Order -> PlatformAccount (打手)
- 多对一：Order -> GameAccount
- 一对多：Order -> OrderLog

#### 打手申请 (WorkerApplication)
👨‍💻 **用户申请成为打手的信息和审核状态。**

| 字段名 | 类型 | 描述 | 约束 |
|-------|------|------|------|
| id | Integer | 申请唯一ID | 主键，自增 |
| user_id | Integer | 申请人用户ID | 外键，唯一，必填 |
| experience | String | 游戏经验描述 | 长度1-1000，必填 |
| preferred_games | Array[String] | 偏好游戏列表 | 可选 |
| status | String | 申请状态 | 如pending/approved/rejected，默认pending |
| admin_notes | String | 管理员备注 | 长度0-500，可选 |
| created_at | DateTime | 创建时间 | 默认当前时间 |
| updated_at | DateTime | 更新时间 | 自动更新 |

**关系**: 
- 一对一：WorkerApplication -> PlatformAccount

### 8.2 枚举类型 🔢

#### UserRole (用户角色)
👥 **用户角色定义了系统中不同用户的权限和功能范围**
- `USER`: 普通用户，可下单、绑定游戏账户
- `WORKER`: 打手用户，可接单、提供游戏服务
- `ADMIN`: 管理员用户，可管理用户、订单和系统配置

#### OrderStatus (订单状态)
📈 **订单状态反映了服务流程中的各个阶段**
- `PENDING_PAYMENT`: 待支付
- `PAID`: 已支付
- `PENDING`: 待接单
- `ACCEPTED`: 已接单
- `IN_PROGRESS`: 进行中
- `PENDING_REVIEW`: 待审核
- `COMPLETED`: 已完成
- `CANCELLED`: 已取消
- `FAILED`: 失败
- `REFUNDING`: 退款中
- `REFUNDED`: 已退款
- `REJECTED`: 已拒绝

#### OrderType (订单类型)
🎯 **订单类型定义了用户需求的服务种类**
- `LEVEL_UP`: 代练升级
- `ITEM_COLLECT`: 物品收集
- `ACHIEVEMENT`: 成就解锁
- `OTHER`: 其他类型

#### DeviceType (设备类型)
💻 **设备类型标识了游戏运行的平台**
- `PC`: 电脑端
- `MOBILE`: 移动端

#### PlatformType (游戏平台类型)
🎮 **游戏平台类型标识了游戏账户所属的平台**
- `STEAM`: Steam平台
- `QQ`: QQ游戏平台
- `WECHAT`: 微信游戏平台
- `OTHER`: 其他游戏平台

## 9. 开发指南 💻

### 9.1 代码规范 📝
- **遵循PEP 8**: 所有Python代码应遵循PEP 8代码风格指南
- **类型注解**: 所有函数和方法都应使用Python类型注解，提高代码可读性和IDE支持
- **文档字符串**: 所有公共函数、类和模块都应包含清晰的文档字符串，描述其功能、参数和返回值
- **命名规范**: 
  - 类名使用大驼峰命名法 (如 `PlatformAccount`)
  - 函数和变量使用小驼峰或下划线命名法 (如 `get_user_info` 或 `user_id`)
  - 常量使用全大写加下划线命名法 (如 `JWT_SECRET`)
- **错误处理**: 明确处理预期的异常情况，提供有意义的错误信息
- **日志记录**: 在关键操作点添加适当的日志记录，便于调试和监控

### 9.2 开发工作流 🔄

1. **环境准备**: 
   - 克隆代码仓库
   - 创建并激活虚拟环境
   - 安装依赖包
   - 配置开发环境变量

2. **代码修改**: 
   - 创建功能分支进行开发
   - 遵循代码规范和项目结构
   - 添加新功能或修复问题
   - 编写测试代码

3. **本地测试**: 
   - 运行开发服务器 (`uvicorn app.main:app --reload`)
   - 使用API文档测试接口
   - 检查日志输出和错误信息

4. **代码提交**: 
   - 确保代码通过本地测试
   - 提交代码前运行代码检查工具
   - 编写清晰的提交信息
   - 推送到远程仓库

### 9.3 添加新功能 🆕

1. **需求分析**: 明确新功能的需求和范围

2. **设计方案**: 
   - 设计数据模型（如需）
   - 设计API端点和参数
   - 设计业务逻辑流程

3. **实现步骤**: 
   - 在 `app/database/modal.py` 中添加或更新数据模型
   - 在 `app/routers/` 目录下创建或更新路由模块
   - 实现业务逻辑，确保错误处理和权限控制
   - 在 `app/utils/` 中添加通用工具函数（如需）
   - 更新相关文档

4. **测试验证**: 
   - 编写单元测试和集成测试
   - 使用API文档进行手动测试
   - 检查日志和错误处理情况

### 9.4 数据库迁移 🗄️

在开发过程中，如需要修改数据库模型结构，可以按照以下步骤进行：

1. **修改数据模型**: 更新 `app/database/modal.py` 中的相关模型定义
2. **创建迁移脚本**: 推荐使用 Alembic 等工具生成数据库迁移脚本
3. **应用迁移**: 执行迁移脚本更新数据库结构
4. **测试验证**: 确保迁移后的数据库结构与应用程序兼容

## 10. 部署指南 🚀

### 10.1 环境要求 📋

- **操作系统**: Linux/Unix (推荐) 或 Windows
- **Python版本**: 3.13+ 
- **数据库**: 
  - 开发环境: SQLite (默认)
  - 生产环境: PostgreSQL 9.6+ 或 MySQL 5.7+
- **Web服务器**: Uvicorn + Gunicorn (生产环境)
- **反向代理**: Nginx (推荐)
- **SSL证书**: 用于HTTPS配置

### 10.2 生产环境配置 🔧

1. **数据库配置**: 
   - 切换到PostgreSQL或MySQL等生产级数据库
   - 配置适当的数据库连接池和性能参数
   - 设置定期备份策略

2. **安全配置**: 
   - 使用强JWT密钥和密码策略
   - 配置HTTPS，避免明文传输
   - 设置适当的文件权限和访问控制
   - 关闭调试模式
   - 配置防火墙规则，限制不必要的端口访问

3. **环境变量**: 
   - 在生产环境中，使用环境变量或配置管理系统设置敏感信息
   - 不要将敏感配置硬编码到代码中或提交到版本控制系统

4. **性能优化**: 
   - 使用Gunicorn作为进程管理器，配合Uvicorn工作器
   - 根据服务器资源和负载情况配置适当数量的工作器
   - 考虑使用缓存机制（如Redis）减轻数据库负载
   - 配置静态文件服务和响应压缩

### 10.3 Docker部署 🐳

推荐使用Docker进行容器化部署，简化环境配置和部署流程。

**示例Dockerfile**:
```dockerfile
FROM python:3.13-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件并安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目代码
COPY . .

# 配置环境变量
ENV PYTHONUNBUFFERED=1

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["gunicorn", "app.main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
