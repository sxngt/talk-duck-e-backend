# API 사용 예제

## 1. 서버 시작

```bash
cd backend
python run.py
```

또는

```bash
make run
```

## 2. Health Check

### Request
```bash
curl http://localhost:8000/api/v1/health
```

### Response
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "development",
  "vector_store": {
    "initialized": true,
    "collection_name": "government_support_documents",
    "document_count": 45,
    "embedding_model": "text-embedding-3-large"
  }
}
```

## 3. 벡터 스토어 초기화

### Request (첫 실행)
```bash
curl -X POST http://localhost:8000/api/v1/initialize \
  -H "Content-Type: application/json" \
  -d '{
    "force_rebuild": false
  }'
```

### Request (강제 재생성)
```bash
curl -X POST http://localhost:8000/api/v1/initialize \
  -H "Content-Type: application/json" \
  -d '{
    "force_rebuild": true
  }'
```

### Response
```json
{
  "success": true,
  "message": "Vector store initialized with 45 document chunks",
  "stats": {
    "initialized": true,
    "collection_name": "government_support_documents",
    "document_count": 45,
    "embedding_model": "text-embedding-3-large",
    "document_stats": {
      "total_chunks": 45,
      "files": {
        "2024_생애주기별_인구정책_사업현황(출산_및_양육)_with_descriptions.pdf": {
          "chunks": 38,
          "total_chars": 45230
        },
        "김해시_출산_양육_지원현황_with_descriptions.pdf": {
          "chunks": 7,
          "total_chars": 8950
        }
      }
    }
  }
}
```

## 4. 챗봇 대화

### 기본 질문
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "김해시에서 제공하는 출산 지원금에 대해 알려주세요",
    "top_k": 5
  }'
```

### Response
```json
{
  "response": "김해시에서는 다음과 같은 출산 지원금을 제공하고 있습니다:\n\n1. **출산축하금**\n   - 첫째: 50만원\n   - 둘째: 100만원\n   - 셋째 이상: 300만원\n\n2. **산후조리비 지원**\n   - 대상: 출산 가정\n   - 금액: 최대 100만원\n\n신청 방법:\n- 주민센터 방문 또는 온라인(복지로) 신청\n- 출생신고 시 함께 신청 가능\n\n자세한 내용은 김해시청 여성가족과(☎055-330-3540)로 문의하시기 바랍니다.",
  "sources": [
    {
      "source": "김해시_출산_양육_지원현황_with_descriptions.pdf",
      "chunk_id": 0,
      "content_preview": "## 김해시 출산 지원 정책\n\n### 출산축하금\n- 첫째: 50만원\n- 둘째: 100만원\n- 셋째 이상: 300만원..."
    },
    {
      "source": "김해시_출산_양육_지원현황_with_descriptions.pdf",
      "chunk_id": 2,
      "content_preview": "### 산후조리비 지원\n출산 가정에 대한 산후조리비를 지원하여..."
    }
  ],
  "metadata": {
    "documents_found": 5,
    "model": "gpt-4-turbo-preview",
    "tokens_used": {
      "prompt": 1250,
      "completion": 320,
      "total": 1570
    },
    "duration_ms": 2456.78
  }
}
```

### 대화 이력 포함
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "신청 방법을 자세히 알려주세요",
    "conversation_history": [
      {
        "role": "user",
        "content": "김해시 출산 지원금에 대해 알려주세요"
      },
      {
        "role": "assistant",
        "content": "김해시에서는 출산축하금, 산후조리비 등을 지원합니다..."
      }
    ],
    "top_k": 3
  }'
```

## 5. 문서 검색

### 기본 검색
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "양육수당",
    "top_k": 10,
    "score_threshold": 0.7
  }'
```

### Response
```json
{
  "results": [
    {
      "content": "## 양육수당 지원\n\n어린이집이나 유치원을 이용하지 않는 가정에 양육수당을 지원합니다.\n\n- 0~11개월: 월 20만원\n- 12~23개월: 월 15만원\n- 24~86개월: 월 10만원",
      "metadata": {
        "source": "2024_생애주기별_인구정책_사업현황(출산_및_양육)_with_descriptions.pdf",
        "chunk_id": 15,
        "total_chunks": 38
      },
      "score": null
    }
  ],
  "total": 10,
  "query": "양육수당",
  "metadata": {
    "top_k": 10,
    "score_threshold": 0.7
  }
}
```

### 높은 정확도 검색
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "첫째 아이 출산 지원금",
    "top_k": 5,
    "score_threshold": 0.85
  }'
```

## 6. 통계 조회

### Request
```bash
curl http://localhost:8000/api/v1/stats
```

### Response
```json
{
  "initialized": true,
  "collection_name": "government_support_documents",
  "document_count": 45,
  "embedding_model": "text-embedding-3-large",
  "persist_directory": "./data/vector_store"
}
```

## 7. Python 클라이언트 예제

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Health Check
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# 2. 초기화
response = requests.post(
    f"{BASE_URL}/initialize",
    json={"force_rebuild": False}
)
print(response.json())

# 3. 채팅
response = requests.post(
    f"{BASE_URL}/chat",
    json={
        "query": "육아휴직 제도에 대해 설명해주세요",
        "top_k": 5
    }
)
result = response.json()
print(result["response"])
print(f"\n참고 문서: {len(result['sources'])}개")

# 4. 검색
response = requests.post(
    f"{BASE_URL}/search",
    json={
        "query": "보육료 지원",
        "top_k": 10
    }
)
results = response.json()
print(f"검색 결과: {results['total']}개")
for idx, result in enumerate(results["results"][:3], 1):
    print(f"\n{idx}. {result['metadata']['source']}")
    print(f"   {result['content'][:100]}...")
```

## 8. JavaScript/TypeScript 클라이언트 예제

```typescript
const BASE_URL = "http://localhost:8000/api/v1";

// Chat
async function chat(query: string) {
  const response = await fetch(`${BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      query,
      top_k: 5,
    }),
  });

  const data = await response.json();
  return data;
}

// Usage
const result = await chat("아이 돌봄 서비스에 대해 알려주세요");
console.log(result.response);
console.log(`참고 문서: ${result.sources.length}개`);
```

## 9. 에러 응답 예제

### 400 Bad Request
```json
{
  "error": "BadRequest",
  "message": "No documents found to process",
  "detail": null
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "query"],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

### 503 Service Unavailable
```json
{
  "detail": "Vector store not initialized. Call /initialize first."
}
```

## 10. 성능 측정

모든 응답에는 처리 시간이 포함됩니다:

```bash
curl -i http://localhost:8000/api/v1/health
```

Response headers:
```
X-Process-Time: 12.34ms
X-API-Version: 1.0.0
```
