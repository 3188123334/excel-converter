import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.convert_api import router as convert_router
from app.api.health_api import router as health_router
from app.config import ensure_dirs

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Excel Converter", version="0.1.0")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health_router)
app.include_router(convert_router)


@app.on_event("startup")
async def startup():
    """启动时初始化目录。"""
    ensure_dirs()
