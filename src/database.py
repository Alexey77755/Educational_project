from sqlalchemy import NullPool, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.config import settings
from src.logger.my_logger import logger

engine = create_async_engine(settings.DB_URL)
engine_null_pool = create_async_engine(settings.DB_URL, poolclass=NullPool)


async def check_connection():

    try:
        # Выполняем легковесный запрос для проверки реального соединения
        logger.info("Database connection check ...")
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
            logger.info("Successful connection to the database...")
    except Exception as e:
        logger.error(f"Database connection failed at startup {e}")
        raise e from e

async_session_maker = async_sessionmaker(bind=engine, expire_on_commit=False)
async_session_maker_null_pool = async_sessionmaker(
    bind=engine_null_pool, expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


# Пример "сырого" запроса
# ===============================
# from sqlalchemy import text

# async def func():
#     async with engine.begin() as conn:
#         res =await conn.execute(text("SELECT version()"))
#         return print (res.fetchone())
#
# asyncio.run(func())
# =====================================
