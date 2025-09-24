from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
import os
import logging
from typing import Optional, List, Type, TypeVar, Any

logger = logging.getLogger("game_club.database")
T = TypeVar("T", bound=SQLModel)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///" + os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'app.db')
)

# 创建数据库目录
if "sqlite" in DATABASE_URL:
    db_path = DATABASE_URL.replace("sqlite+aiosqlite:///", "")
    db_dir = os.path.dirname(db_path)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
        logger.info(f"Created database directory: {db_dir}")

# 创建异步引擎
engine = create_async_engine(
    DATABASE_URL,
    echo=os.getenv("SQLALCHEMY_ECHO", "False").lower() == "true",
    future=True,
    connect_args={} if "sqlite" not in DATABASE_URL else {"check_same_thread": False}
)

async_session = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# ---------------------- DB工具 ----------------------
async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    logger.info("Database tables created successfully")

async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session

async def create_entity(session: AsyncSession, entity: T) -> T:
    session.add(entity)
    await session.flush()
    await session.commit()  # 提交事务以持久化数据
    await session.refresh(entity)
    logger.info(f"Created entity: {entity.__class__.__name__} with ID: {getattr(entity, 'id', getattr(entity, 'uid', None))}")
    return entity

async def get_entity_by_id(session: AsyncSession, model: Type[T], id: int) -> Optional[T]:
    result = await session.get(model, id)
    if result:
        logger.info(f"Retrieved {model.__name__} with ID: {id}")
    return result

async def get_entities(session: AsyncSession, model: Type[T], offset: int = 0, limit: int = 100) -> List[T]:
    statement = model.select().offset(offset).limit(limit)
    result = await session.execute(statement)  # type: ignore
    entities = result.scalars().all()  # type: ignore
    logger.info(f"Retrieved {len(entities)} {model.__name__} records (offset: {offset}, limit: {limit})")
    return entities

async def update_entity(session: AsyncSession, model: Type[T], id: int, **fields: Any) -> Optional[T]:
    obj = await get_entity_by_id(session, model, id)
    if not obj:
        return None
    updated_fields = []
    for key, value in fields.items():
        if hasattr(obj, key) and getattr(obj, key) != value:
            setattr(obj, key, value)
            updated_fields.append(key)
    if updated_fields:
        await session.flush()
        await session.commit()  # 提交事务以持久化数据
        await session.refresh(obj)
        logger.info(f"Updated {model.__name__} with ID: {id}, fields: {', '.join(updated_fields)}")
    return obj

async def delete_entity(session: AsyncSession, model: Type[T], id: int) -> bool:
    obj = await get_entity_by_id(session, model, id)
    if not obj:
        return False
    await session.delete(obj)
    await session.flush()
    await session.commit()  # 提交事务以持久化数据
    logger.info(f"Deleted {model.__name__} with ID: {id}")
    return True

async def execute_query(session: AsyncSession, query: Any, **params: Any) -> Any:
    result = await session.execute(query, params)
    logger.info(f"Executed custom query")
    return result
