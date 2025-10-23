from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

#首先需要读取数据库中的数据库配置
DB_HOST=os.getenv("DB_HOST")
DB_PORT=os.getenv("DB_PORT")
DB_USER=os.getenv("DB_USER")
DB_PASSWORD=os.getenv("DB_PASSWORD")
DB_NAME=os.getenv("DB_NAME")

#创建数据库的公式:"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
SQL_URL=f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

#创建数据库引擎
engine=create_engine(
    SQL_URL,
    pool_size=10,
    max_overflow=10,
    pool_recycle=300
)

#创建数据库会话工厂
session_factory=sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

#创建基类Base
Base=declarative_base()

#定义函数get_db供接口使用
def get_db():
    db=session_factory()
    try:
        yield db
    finally:
        db.close()

#创建数据库连接测试函数
from sqlalchemy.exc import OperationalError
from sqlalchemy import text
def test_connection():
    try:
        # 先连接到不指定数据库的服务端，确保数据库存在
        base_url = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/"
        base_engine = create_engine(base_url)
        with base_engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
            print(f"✅ 数据库 `{DB_NAME}` 已创建或已存在")
        # 再连接到目标数据库并做一次健康检查
        test_engine = create_engine(SQL_URL)
        with test_engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print(f"✅ 数据库连接成功! 测试查询结果: {result.scalar()}")
        return test_engine
    except OperationalError as e:
        print(f"❌ 数据库连接失败: {str(e)}（可能是数据库账号/密码错误或服务未启动）")
        raise
    except Exception as e:
        print(f"❌ 未知错误: {str(e)}")
        raise