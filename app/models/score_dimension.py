from pydantic import BaseModel, Field
from typing import List, Optional, Union

class WorkflowInput(BaseModel):
    """工作流输入数据模型"""
    problem: str = Field(..., alias="question_content", description="题目内容")
    answer: str = Field(..., alias="standard_answer", description="标准答案")
    totalScore: Union[int, float] = Field(..., alias="total_score", description="题目总分")
    subject_name: str = Field(..., alias="subject_chs", description="学科名称")
    
    class Config:
        populate_by_name = True  # 允许使用原字段名或别名


class ScoreDimension(BaseModel):
    """评分维度模型"""
    dimension_name: str
    dimension_score: str
    evaluation_criteria: str


class ScoreDimensionContainer(BaseModel):
    """评分维度容器模型"""
    score_dimension: List[ScoreDimension]


class WorkflowOutput(BaseModel):
    """工作流输出数据模型"""
    breakdown_type: Optional[str] = None
    score_dimension: ScoreDimensionContainer


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str


class RootResponse(BaseModel):
    """根路径响应模型"""
    message: str
    status: str
