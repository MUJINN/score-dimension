# 评分维度生成服务 - API 使用指南

## 快速开始

### 1. 环境准备

确保已安装 Python 3.8+ 和必要的依赖包：

```bash
# 克隆项目
git clone <repository-url>
cd score-dimension

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置服务

创建 `.env` 文件并配置 Dify API 密钥：

```env
DIFY_API_KEY=app-6Fpmp9uJW5Tlc13f6gEcejV8
```

### 3. 启动服务

```bash
# 开发模式（支持热重载）
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080

# 或使用 Python 模块方式
python -m app.main
```

服务启动后，可以访问：
- API 文档: http://127.0.0.1:8080/docs
- ReDoc 文档: http://127.0.0.1:8080/redoc

## API 调用示例

### 使用 cURL

```bash
# 生成评分维度
curl -X POST "http://127.0.0.1:8080/api/v1/generate_score_dimensions" \
  -H "Content-Type: application/json" \
  -d '{
    "question_content": "计算：(1) 2+3×4; (2) 15÷3-2",
    "standard_answer": "(1) 2+3×4=2+12=14; (2) 15÷3-2=5-2=3",
    "total_score": "10",
    "subject_chs": "数学"
  }'
```

### 使用 Python Requests

```python
import requests

url = "http://127.0.0.1:8080/api/v1/generate_score_dimensions"
data = {
    "question_content": "计算：(1) 2+3×4; (2) 15÷3-2",
    "standard_answer": "(1) 2+3×4=2+12=14; (2) 15÷3-2=5-2=3",
    "total_score": "10",
    "subject_chs": "数学"
}

response = requests.post(url, json=data)
result = response.json()
print(result)
```

### 使用 Python Httpx (异步)

```python
import httpx
import asyncio

async def generate_dimensions():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://127.0.0.1:8080/api/v1/generate_score_dimensions",
            json={
                "question_content": "解方程：x^2 - 5x + 6 = 0",
                "standard_answer": "x1 = 2, x2 = 3",
                "total_score": "10",
                "subject_chs": "数学"
            },
            timeout=60.0
        )
        return response.json()

# 运行
result = asyncio.run(generate_dimensions())
print(result)
```

### 使用 JavaScript/Node.js

```javascript
const axios = require('axios');

async function generateDimensions() {
    try {
        const response = await axios.post(
            'http://127.0.0.1:8080/api/v1/generate_score_dimensions',
            {
                question_content: "解方程：x^2 - 5x + 6 = 0",
                standard_answer: "x1 = 2, x2 = 3",
                total_score: "10",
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

### 使用 Postman

1. 创建新请求
2. 设置方法为 `POST`
3. URL: `http://127.0.0.1:8080/api/v1/generate_score_dimensions`
4. Headers: `Content-Type: application/json`
5. Body (raw JSON):
```json
{
    "question_content": "题目内容",
    "standard_answer": "标准答案",
    "total_score": "10",
    "subject_chs": "数学"
}
```

## 实际应用场景

### 场景1：数学计算题评分

```python
import requests

def generate_math_scoring():
    response = requests.post(
        "http://127.0.0.1:8088/api/v1/generate_score_dimensions",
        json={
            "question_content": "计算下列各题：\n(1) 25 × 4 + 36 ÷ 6\n(2) (45 - 15) ÷ 5 + 8",
            "standard_answer": "(1) 100 + 6 = 106\n(2) 30 ÷ 5 + 8 = 6 + 8 = 14",
            "total_score": "8",
            "subject_chs": "数学"
        }
    )
    
    result = response.json()
    
    # 解析评分维度
    dimensions = result['score_dimension']['score_dimension']
    
    print(f"题型：{result.get('breakdown_type', '未分类')}")
    print("\n评分维度：")
    for dim in dimensions:
        print(f"- {dim['dimension_name']} ({dim['dimension_score']})")
        print(f"  评分标准：{dim['evaluation_criteria']}")
    
    return result

# 调用示例
scoring_result = generate_math_scoring()
```

### 场景2：批量处理题目

```python
import asyncio
import httpx

async def batch_process_questions(questions):
    """批量处理多道题目的评分维度生成"""
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        tasks = []
        for question in questions:
            task = client.post(
                "http://127.0.0.1:8080/api/v1/generate_score_dimensions",
                json=question
            )
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        results = [resp.json() for resp in responses]
        
    return results

# 准备题目数据
questions = [
    {
        "question_content": "计算：12 + 8",
        "standard_answer": "20",
        "total_score": "5",
        "subject_chs": "数学"
    },
    {
        "question_content": "解方程：2x + 5 = 15",
        "standard_answer": "x = 5",
        "total_score": "10",
        "subject_chs": "数学"
    }
]

# 批量处理
results = asyncio.run(batch_process_questions(questions))
for i, result in enumerate(results, 1):
    print(f"\n题目{i}评分维度：")
    print(result)
```

### 场景3：集成到评分系统

```python
class ScoringSystem:
    def __init__(self, api_url="http://127.0.0.1:8080"):
        self.api_url = api_url
        
    def get_scoring_dimensions(self, question_data):
        """获取题目的评分维度"""
        response = requests.post(
            f"{self.api_url}/api/v1/generate_score_dimensions",
            json=question_data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"API错误: {response.status_code} - {response.text}")
    
    def create_scoring_rubric(self, question_data):
        """创建评分规则表"""
        dimensions = self.get_scoring_dimensions(question_data)
        
        rubric = {
            "题型": dimensions.get("breakdown_type"),
            "总分": question_data["total_score"],
            "评分细则": []
        }
        
        for dim in dimensions["score_dimension"]["score_dimension"]:
            rubric["评分细则"].append({
                "维度": dim["dimension_name"],
                "分值": dim["dimension_score"],
                "标准": dim["evaluation_criteria"]
            })
        
        return rubric

# 使用示例
scoring_system = ScoringSystem()

question = {
    "question_content": "简述牛顿第一定律",
    "standard_answer": "牛顿第一定律：任何物体都要保持匀速直线运动或静止状态，直到外力迫使它改变运动状态为止。",
    "total_score": "10",
    "subject_chs": "物理"
}

rubric = scoring_system.create_scoring_rubric(question)
print(rubric)
```

## 错误处理

### 处理常见错误

```python
import requests
from requests.exceptions import RequestException

def safe_api_call(data):
    try:
        response = requests.post(
            "http://127.0.0.1:8080/api/v1/generate_score_dimensions",
            json=data,
            timeout=60
        )
        
        # 检查HTTP状态码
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
            
    except RequestException as e:
        return {"success": False, "error": f"网络错误: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": f"系统错误: {str(e)}"}

# 使用示例
result = safe_api_call({
    "question_content": "题目",
    "standard_answer": "答案",
    "total_score": "10",
    "subject_chs": "数学"
})

if result["success"]:
    print("成功:", result["data"])
else:
    print("失败:", result["error"])
```

## 性能优化建议

1. **使用连接池**：对于频繁调用，使用 httpx 的连接池
2. **异步处理**：批量请求时使用异步调用
3. **合理设置超时**：根据题目复杂度调整超时时间
4. **错误重试**：实现指数退避的重试机制
5. **缓存结果**：对相同题目缓存评分维度结果

## 常见问题

### Q1: 接口调用超时怎么办？
A: 可以适当增加超时时间，或检查 Dify 服务状态。

### Q2: 如何处理中文乱码？
A: 确保请求头设置 `Content-Type: application/json` 并使用 UTF-8 编码。

### Q3: 批量处理的并发限制？
A: 建议控制并发数在 10 以内，避免服务器压力过大。

### Q4: 如何获取更详细的错误信息？
A: 查看服务端日志或使用 `/docs` 页面的交互式 API 测试。

## 联系支持

如有问题或需要帮助，请通过以下方式联系：
- 项目 Issues: [GitHub Issues]
- API 文档: http://127.0.0.1:8080/docs
- 技术支持邮箱: support@example.com