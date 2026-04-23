import httpx
import json
from typing import Dict, Any
from fastapi import HTTPException

from app.core.config import settings
from app.models import WorkflowInput, WorkflowOutput, ScoreDimensionContainer


class DifyService:
    """Dify工作流服务"""
    
    def __init__(self):
        self.api_url = settings.DIFY_API_URL
        self.api_key = settings.DIFY_API_KEY
        self.workflow_user = settings.WORKFLOW_USER
        self.timeout = settings.REQUEST_TIMEOUT
    
    async def generate_score_dimensions(self, inputs: WorkflowInput) -> WorkflowOutput:
        """
        调用Dify工作流生成评分维度
        
        Args:
            inputs: 工作流输入参数
            
        Returns:
            WorkflowOutput: 评分维度结果
            
        Raises:
            HTTPException: API调用失败时抛出
        """
        try:
            # 准备请求数据
            request_data = {
                "question_content": inputs.problem,
                "standard_answer": inputs.answer,
                "total_score": inputs.totalScore,
                "subject_chs": inputs.subject_name
            }
            
            print(f"正在调用 Dify API: {self.api_url}")
            print(f"请求数据: {request_data}")
            
            # 设置请求头
            headers = {
                "Content-Type": "application/json"
            }

            # 如果有 API key，则添加 Authorization 头部
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            # 调用Dify API
            print(f"开始请求，超时时间: {self.timeout}秒")
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    json=request_data,
                    headers=headers,
                    timeout=self.timeout
                )
            
            print(f"收到响应，状态码: {response.status_code}")
                
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Dify API调用失败: {response.text}"
                )
                
            # 解析响应数据
            return self._parse_response(response)
            
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=504,
                detail="Dify API调用超时"
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"生成评分维度时发生错误: {str(e)}"
            )
    
    def _parse_response(self, response: httpx.Response) -> WorkflowOutput:
        """
        解析Dify API响应
        
        Args:
            response: HTTP响应对象
            
        Returns:
            WorkflowOutput: 解析后的输出对象
            
        Raises:
            HTTPException: 解析失败时抛出
        """
        try:
            response_data = response.json()
            print(f"原始响应数据: {json.dumps(response_data, indent=2, ensure_ascii=False)}")

            # n8n 直接返回格式 {"breakdown_type": "...", "score_dimension": [...]}
            if "breakdown_type" in response_data and "score_dimension" in response_data:
                score_dim = response_data["score_dimension"]

                # 如果 score_dimension 是数组，直接包装返回
                if isinstance(score_dim, list):
                    return WorkflowOutput(
                        breakdown_type=response_data.get("breakdown_type"),
                        score_dimension=ScoreDimensionContainer(
                            score_dimension=score_dim
                        )
                    )
                # 如果是嵌套结构，提取数组
                elif isinstance(score_dim, dict) and "score_dimension" in score_dim:
                    return WorkflowOutput(
                        breakdown_type=response_data.get("breakdown_type"),
                        score_dimension=ScoreDimensionContainer(
                            score_dimension=score_dim["score_dimension"]
                        )
                    )

            # Dify 标准格式: data.outputs
            if "data" in response_data and "outputs" in response_data["data"]:
                outputs = response_data["data"]["outputs"]

                # 处理嵌套的score_dimension结构
                if "score_dimension" in outputs:
                    score_dim = outputs["score_dimension"]

                    # 情况1: 嵌套结构 {"score_dimension": {"score_dimension": [...]}}
                    if isinstance(score_dim, dict) and "score_dimension" in score_dim:
                        return WorkflowOutput(
                            breakdown_type=outputs.get("breakdown_type"),
                            score_dimension=ScoreDimensionContainer(
                                score_dimension=score_dim["score_dimension"]
                            )
                        )
                    # 情况2: 直接数组结构 {"score_dimension": [...]}
                    elif isinstance(score_dim, list):
                        return WorkflowOutput(
                            breakdown_type=outputs.get("breakdown_type"),
                            score_dimension=ScoreDimensionContainer(
                                score_dimension=score_dim
                            )
                        )

                # 其他情况
                return WorkflowOutput(**outputs)

            # 如果没有data.outputs字段，尝试直接使用data或整个响应
            if "data" in response_data:
                return WorkflowOutput(**response_data["data"])

            return WorkflowOutput(**response_data)
                    
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500,
                detail=f"响应数据格式错误: {response.text}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"解析响应数据时发生错误: {str(e)}"
            )


# 创建服务实例
dify_service = DifyService()
