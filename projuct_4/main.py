from dotenv import load_dotenv
load_dotenv()
#因为mian.app文件不在app目录下，所以需要保险起见，需要在main.app文件中导入load_dotenv函数

from app.router import router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.basemodel import test_connection,Base

#首先进行数据库连接的验证，创建需要的数据库表
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        engine = test_connection()
        Base.metadata.create_all(bind=engine)
        print("✅ 数据库表创建成功（若表已存在则跳过）")
    except Exception as e:
        print(f"❌ 应用启动失败: {str(e)}")
        raise
    yield

#创建应用
app=FastAPI(
    title="这是一个简单大的后端",
    description="这是一个总结",
    version='0.0.1',
    lifespan=lifespan
)

#然后进行跨域操作
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

#注册路由
app.include_router(router)

#创建根路由
@app.get("/")
def read_root():
    return {"message": "Project4 API 正在运行"}

#启动后端应用
if __name__ == "__main__":

    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8084)