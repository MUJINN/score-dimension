from fastapi import APIRouter

from app.models import HealthResponse, RootResponse


router = APIRouter(tags=["健康检查"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    健康检查端点
    
    用于检查服务是否正常运行。
    
    Returns:
        HealthResponse: 包含服务状态的响应
    """
    return HealthResponse(status="healthy")


@router.get("/", response_model=RootResponse)
async def root():
    """
    根路径
    
    返回服务基本信息。
    
    Returns:
        RootResponse: 包含服务消息和状态的响应
    """
    return RootResponse(
        message="评分维度生成服务已启动",
        status="running"
    )