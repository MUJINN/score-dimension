# 评分维度生成服务 API 接口文档

## 1. 概述

评分维度生成服务是一个基于 FastAPI 和 Dify 平台构建的智能化服务，用于自动识别题型并生成评分维度，提升教育评估的自动化水平。

### 1.1 服务信息

- **服务名称**: 评分维度生成服务
- **版本**: 1.0.0
- **基础路径**: `http://10.12.40.13:8080`
- **API 文档**: `http://10.12.40.13:8080/docs` (Swagger UI)
- **ReDoc 文档**: `http://10.12.40.13:8080/redoc`

### 1.2 核心功能

- 题型自动识别（breakdown_type）
- 评分维度生成（scoring_dimensions）
- 标准化 API 接口供外部调用

## 2. 接口列表

### 2.1 生成评分维度接口

**接口地址**: `POST /api/v1/generate_score_dimensions`

**功能说明**: 根据题目内容、标准答案、总分和学科生成评分维度和细分题型。

#### 请求参数

**请求头**:
```
Content-Type: application/json
```

**请求体** (application/json):
```json
{
  "question_content": "题目内容",
  "standard_answer": "标准答案",
  "total_score": "总分",
  "subject_chs": "学科名称"
}
```

**参数说明**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| question_content | string | 是 | 题目内容，最大长度48000字符 |
| standard_answer | string | 是 | 标准答案，最大长度48000字符 |
| total_score | number | 是 | 题目总分 |
| subject_chs | string | 是 | 学科中文名称 |

#### 响应结果

**成功响应** (200 OK):
```json
{
  "breakdown_type": "数学计算题",
  "score_dimension": {
    "score_dimension": [
      {
        "dimension_name": "计算准确性",
        "dimension_score": "2分",
        "evaluation_criteria": "完全正确得2分，部分正确得1分，错误得0分。该维度评估学生是否能够准确计算。"
      },
      {
        "dimension_name": "解题步骤",
        "dimension_score": "3分",
        "evaluation_criteria": "步骤完整清晰得3分，步骤基本完整得2分，步骤不完整得1分，无步骤得0分。"
      }
    ]
  }
}
```

**响应字段说明**:
| 字段名 | 类型 | 说明 |
|--------|------|------|
| breakdown_type | string/null | 细分题型标签 |
| score_dimension | object | 评分维度容器 |
| score_dimension.score_dimension | array | 评分维度列表 |
| dimension_name | string | 评分维度名称 |
| dimension_score | string | 该维度的分值 |
| evaluation_criteria | string | 评分标准和规则说明 |

#### 错误响应

**错误响应格式**:
```json
{
  "detail": "错误信息描述"
}
```

**常见错误码**:
| 状态码 | 说明 | 示例 |
|--------|------|------|
| 400 | 请求参数错误 | 缺少必填字段 |
| 422 | 参数验证失败 | 数据格式不正确 |
| 500 | 服务器内部错误 | Dify API调用失败 |
| 504 | 网关超时 | Dify API调用超时 |

### 2.2 测试评分维度接口

**接口地址**: `POST /api/v1/test_score_dimensions`

**功能说明**: 测试端点，返回模拟数据，不调用Dify API。用于测试接口连通性和数据格式。

#### 请求参数

同 [生成评分维度接口](#请求参数)

#### 响应结果

同 [生成评分维度接口](#响应结果)

### 2.3 健康检查接口

**接口地址**: `GET /health`

**功能说明**: 检查服务运行状态

**响应结果**:
```json
{
  "status": "healthy"
}
```

### 2.4 服务状态接口

**接口地址**: `GET /`

**功能说明**: 获取服务基本信息

**响应结果**:
```json
{
  "message": "评分维度生成服务已启动",
  "status": "running"
}
```

## 3. 数据模型

### 3.1 请求数据模型 (WorkflowInput)

```python
class WorkflowInput(BaseModel):
    question_content: str  // 题目内容
    standard_answer: str   // 标准答案
    total_score: Union[int, float]  // 题目总分
    subject_chs: str       // 学科名称
```

### 3.2 响应数据模型 (WorkflowOutput)

```python
class WorkflowOutput(BaseModel):
    breakdown_type: Optional[str] = None  // 细分题型
    score_dimension: ScoreDimensionContainer  // 评分维度容器

class ScoreDimensionContainer(BaseModel):
    score_dimension: List[ScoreDimension]  // 评分维度列表

class ScoreDimension(BaseModel):
    dimension_name: str         // 维度名称
    dimension_score: str        // 维度分值
    evaluation_criteria: str    // 评分标准
```

## 4. 使用示例

### 4.1 cURL 示例

```bash
curl -X POST "http://10.12.40.13:8080/api/v1/generate_score_dimensions" \
  -H "Content-Type: application/json" \
  -d '{
    "question_content": "已知集合A={1,2,3}，求集合A的所有子集。",
    "standard_answer": "集合A的所有子集为：∅, {1}, {2}, {3}, {1,2}, {1,3}, {2,3}, {1,2,3}",
    "total_score": 10,
    "subject_chs": "数学"
  }'
```

### 4.2 Python 示例 (使用 requests)

```python
import requests

url = "http://10.12.40.13:8080/api/v1/generate_score_dimensions"
data = {
    "question_content": "计算：(1) 2+3×4; (2) 15÷3-2",
    "standard_answer": "(1) 2+3×4=2+12=14; (2) 15÷3-2=5-2=3",
    "total_score": 10,
    "subject_chs": "数学"
}

response = requests.post(url, json=data)
result = response.json()
print(result)
```

### 4.3 Python 示例 (使用 httpx 异步)

```python
import httpx
import asyncio

async def generate_score_dimensions():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://10.12.40.13:8080/api/v1/generate_score_dimensions",
            json={
                "question_content": "题目内容",
                "standard_answer": "标准答案",
                "total_score": 10,
                "subject_chs": "数学"
            },
            timeout=60.0
        )
        return response.json()

// 运行示例
result = asyncio.run(generate_score_dimensions())
print(result)
```

### 4.4 JavaScript/Node.js 示例

```javascript
const axios = require('axios');

async function generateDimensions() {
    try {
        const response = await axios.post(
            'http://10.12.40.13:8080/api/v1/generate_score_dimensions',
            {
                question_content: "解方程：x^2 - 5x + 6 = 0",
                standard_answer: "x1 = 2, x2 = 3",
                total_score: 10,
                subject_chs: "数学"
            }
        );
        console.log(response.data);
    } catch (error) {
        console.error('Error:', error.response?.data || error.message);
    }
}

generateDimensions();
```

## 5. 部署与配置

### 5.1 环境变量配置

创建 `.env` 文件并配置以下环境变量：

```env
// Dify API 配置
DIFY_API_KEY=your-api-key-here
DIFY_API_URL=http://dify.iyunxiao.com/v1/workflows/run

// 服务配置
HOST=0.0.0.0
PORT=8080
REQUEST_TIMEOUT=60.0
```

### 5.2 开发环境部署

```bash
// 安装依赖
pip install -r requirements.txt

// 运行服务（开发模式）
uvicorn app.main:app --reload --host 10.12.40.13 --port 8080
```

### 5.3 生产环境部署

```bash
// 使用 gunicorn 运行
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8080

// 或使用 Docker
docker build -t score-dimension-service .
docker run -p 8080:8080 score-dimension-service
```

## 6. 监控与日志

- 服务健康检查: `GET /health`
- 详细日志记录所有 API 调用
- 支持日志级别配置
- Dify API 响应数据自动记录

## 7. 错误处理最佳实践

在集成此服务时，建议按照以下方式处理错误：

```python
import requests
from requests.exceptions import RequestException

def safe_api_call(data):
    try {
        response = requests.post(
            "http://10.12.40.13:8080/api/v1/generate_score_dimensions",
            json=data,
            timeout=60
        )
        
        // 检查HTTP状态码
        if response.status_code == 200:
            return {"success": True, "data": response.json()}
        elif response.status_code == 400:
            return {"success": False, "error": "请求参数错误", "detail": response.json()}
        elif response.status_code == 422:
            return {"success": False, "error": "数据验证失败", "detail": response.json()}
        elif response.status_code == 504:
            return {"success": False, "error": "请求超时"}
        else:
            return {"success": False, "error": f"未知错误: {response.status_code}"}
            
    } catch (RequestException e) {
        return {"success": False, "error": f"网络错误: {str(e)}"}
    } catch (Exception e) {
        return {"success": False, "error": f"系统错误: {str(e)}"}
    }
```

## 8. 性能优化建议

1. **使用连接池**：对于频繁调用，使用 httpx 的连接池
2. **异步处理**：批量请求时使用异步调用
3. **合理设置超时**：根据题目复杂度调整超时时间
4. **错误重试**：实现指数退避的重试机制
5. **缓存结果**：对相同题目缓存评分维度结果