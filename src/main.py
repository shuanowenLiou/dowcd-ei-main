import logging
from fastapi import FastAPI, Depends, Response
from fastapi.middleware.cors import CORSMiddleware
from src.config.settings import Settings
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.db.dependencies import get_session
from src.api.auth import router as auth_router
from src.api.hospital import router as hospital_router
from src.api.latest_queue_count import router as latest_queue_count_router
from src.api.queue_count import router as queue_count_router
from src.application.exception_handlers import (
    auth_exception_handler,
    hospital_exception_handler,
    queue_count_exception_handler,
)
from src.domain.auth.exceptions import AuthException
from src.domain.hospital.exceptions import HospitalException
from src.domain.queue_count.exceptions import QueueCountException

settings = Settings()

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:     %(name)s - %(message)s'
)

app = FastAPI()

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# 註冊異常處理器
app.add_exception_handler(AuthException, auth_exception_handler)
app.add_exception_handler(HospitalException, hospital_exception_handler)
app.add_exception_handler(QueueCountException, queue_count_exception_handler)

# 註冊 routers
app.include_router(auth_router)
app.include_router(hospital_router)
app.include_router(latest_queue_count_router)
app.include_router(queue_count_router)

@app.get("/health")
def health():
    return {
        "status": "ok",
    }

@app.head("/health")
def health_head():
    return Response(status_code=200)

@app.get("/settings")
def health():
    return {
        "env": settings.ENV,
        "log_level": settings.LOG_LEVEL,
    }

@app.get("/db-info")
def db_info(db: Session = Depends(get_session)):
    conn = db.connection()
    result = conn.execute(text("""
        SELECT current_database(), 
               current_user, 
               version(), 
               inet_server_addr(), 
               inet_server_port()
        """))
    row = result.fetchone()
    return {
        "ok": True,
        "database": row[0],
        "user": row[1],
        "version": row[2],
        "host": str(row[3]) if row[3] else "localhost",
        "port": row[4]
    }
