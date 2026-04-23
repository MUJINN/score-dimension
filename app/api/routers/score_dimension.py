from fastapi import APIRouter, HTTPException
import time
import asyncio
import re

from app.models import WorkflowInput, WorkflowOutput, ScoreDimensionContainer, ScoreDimension
from app.services import dify_service


router = APIRouter(
    prefix="/api/v1",
    tags=["评分维度"]
)


def filter_base64_images(text: str) -> str:
    """
    过滤文本中的base64图片数据

    Args:
        text: 包含base64图片的原始文本

    Returns:
        str: 过滤后的文本，base64图片替换为占位符
    """
    # 匹配常见的base64图片格式
    # 包括 <img src="data:image/xxx;base64,..." /> 格式
    pattern1 = r'<img[^>]*src=["\']data:image/[^;]+;base64,[^"\']*["\'][^>]*>'
    text = re.sub(pattern1, '[图片]', text)

    # 匹配 data:image/xxx;base64,... 格式
    pattern2 = r'data:image/[^;]+;base64,[A-Za-z0-9+/=]+'
    text = re.sub(pattern2, '[图片]', text)

    # 匹配markdown格式的base64图片 ![...](data:image/xxx;base64,...)
    pattern3 = r'!\[[^\]]*\]\(data:image/[^;]+;base64,[^)]+\)'
    text = re.sub(pattern3, '![图片]', text)

    return text


@router.post("/generate_score_dimensions", response_model=WorkflowOutput)
async def generate_score_dimensions(inputs: WorkflowInput):
    """
    生成评分维度

    调用Dify工作流根据题目内容、标准答案、总分和学科生成评分维度。

    Args:
        inputs: 包含题目内容、标准答案、总分和学科的输入参数

    Returns:
        WorkflowOutput: 包含细分题型和评分维度的结果
    """
    start_time = time.time()
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 开始处理请求")

    # 过滤题目内容和标准答案中的base64图片
    original_question_len = len(inputs.problem)
    original_answer_len = len(inputs.answer)

    inputs.problem = filter_base64_images(inputs.problem)
    inputs.answer = filter_base64_images(inputs.answer)

    filtered_question_len = len(inputs.problem)
    filtered_answer_len = len(inputs.answer)

    if original_question_len != filtered_question_len:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 已过滤题目内容中的base64图片，原始长度: {original_question_len}, 过滤后长度: {filtered_question_len}")
    if original_answer_len != filtered_answer_len:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 已过滤标准答案中的base64图片，原始长度: {original_answer_len}, 过滤后长度: {filtered_answer_len}")

    try:
        result = await dify_service.generate_score_dimensions(inputs)
        end_time = time.time()
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 请求处理完成，耗时: {end_time - start_time:.2f}秒")
        return result
    except Exception as e:
        end_time = time.time()
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 请求处理失败，耗时: {end_time - start_time:.2f}秒，错误: {str(e)}")
        raise


@router.post("/test_score_dimensions", response_model=WorkflowOutput)
async def test_score_dimensions(inputs: WorkflowInput):
    """
    测试端点 - 返回模拟数据，不调用Dify API
    """
    # 过滤题目内容和标准答案中的base64图片
    original_question_len = len(inputs.problem)
    original_answer_len = len(inputs.answer)

    inputs.problem = filter_base64_images(inputs.problem)
    inputs.answer = filter_base64_images(inputs.answer)

    filtered_question_len = len(inputs.problem)
    filtered_answer_len = len(inputs.answer)

    print(f"收到测试请求: {inputs.problem[:50]}...")
    if original_question_len != filtered_question_len:
        print(f"已过滤题目内容中的base64图片，原始长度: {original_question_len}, 过滤后长度: {filtered_question_len}")
    if original_answer_len != filtered_answer_len:
        print(f"已过滤标准答案中的base64图片，原始长度: {original_answer_len}, 过滤后长度: {filtered_answer_len}")

    # 模拟一些处理时间
    await asyncio.sleep(2)

    # 返回模拟数据
    mock_result = WorkflowOutput(
        breakdown_type=f"{inputs.subject_name}计算题",
        score_dimension=ScoreDimensionContainer(
            score_dimension=[
                ScoreDimension(
                    dimension_name="解题步骤",
                    dimension_score="5分",
                    evaluation_criteria="步骤完整清晰得5分，步骤基本完整得3-4分，步骤不完整得1-2分，无步骤得0分。"
                ),
                ScoreDimension(
                    dimension_name="计算准确性",
                    dimension_score="5分",
                    evaluation_criteria="完全正确得5分，部分正确得3分，错误得0分。"
                )
            ]
        )
    )
    
    print("返回模拟数据")
    return mock_result