"""
ML Service - FastAPI 애플리케이션
"""
import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# 공통 모듈 경로 추가
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.config import MLServiceConfig
from app.titanic import router as titanic_router  # titanic 패키지에서 router 임포트
from app.seoul_crime import router as seoul_router  # seoul_crime 패키지에서 router 임포트
from app.us_unemployment import router as usa_router  # us_unemployment 패키지에서 router 임포트
from common.middleware import LoggingMiddleware
from common.utils import setup_logging

# 설정 로드
config = MLServiceConfig()

# 로깅 설정
logger = setup_logging(config.service_name)

# FastAPI 앱 생성
app = FastAPI(
    title="ML Service API",
    description="머신러닝 서비스 API 문서 - Titanic 생존 예측",
    version=config.service_version
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 미들웨어 추가
app.add_middleware(LoggingMiddleware)

# Titanic 라우터 등록
# app.titanic 모듈의 router를 FastAPI 앱에 포함
# 이제 /titanic/* 엔드포인트들이 사용 가능합니다
app.include_router(titanic_router)

# Seoul Crime 라우터 등록
# app.seoul_crime 모듈의 router를 FastAPI 앱에 포함
# 이제 /seoul/* 엔드포인트들이 사용 가능합니다
app.include_router(seoul_router)

# US Unemployment 라우터 등록
# app.us_unemployment 모듈의 router를 FastAPI 앱에 포함
# 이제 /usa/* 엔드포인트들이 사용 가능합니다
app.include_router(usa_router)


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "service": config.service_name,
        "version": config.service_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """서비스 시작 시 실행"""
    logger.info(f"{config.service_name} v{config.service_version} started on port {config.port}")


@app.on_event("shutdown")
async def shutdown_event():
    """서비스 종료 시 실행"""
    logger.info(f"{config.service_name} shutting down")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=config.port)
