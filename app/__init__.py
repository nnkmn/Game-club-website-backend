# Game Club 后端应用初始化文件

__version__ = "0.1.0"

# 导出主要模块以便于导入
from app.main import app
from app.database import engine, async_session