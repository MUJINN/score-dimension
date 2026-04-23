import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    # 环境配置
    ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # API配置
    API_TITLE: str = "评分维度生成服务"
    API_DESCRIPTION: str = "基于Dify工作流的评分维度生成API"
    API_VERSION: str = "1.0.0"
    
    # 服务器配置 (与.env文件保持一致)
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8080
    HOST: Optional[str] = None  # 向后兼容
    PORT: Optional[int] = None  # 向后兼容
    
    # Dify配置 (与.env文件保持一致)
    DIFY_API_URL: str = "https://n8n.iyunxiao.com/webhook/ai_group/get_dimension"
    DIFY_API_KEY: str = ""
    DIFY_TIMEOUT: int = 200
    WORKFLOW_USER: str = "abc-123"
    
    # HTTP客户端配置
    REQUEST_TIMEOUT: float = 200  # 与DIFY_TIMEOUT保持一致
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 处理向后兼容
        if self.HOST is None:
            self.HOST = self.API_HOST
        if self.PORT is None:
            self.PORT = self.API_PORT
        # 同步超时设置
        self.REQUEST_TIMEOUT = float(self.DIFY_TIMEOUT)
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"  # 允许额外的字段


# 创建全局配置实例
settings = Settings()