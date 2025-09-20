# 이래가꼬 정부지원 챗봇 Backend

정부의 출산 및 양육 지원사업 정보를 제공하는 RAG 기반 AI 챗봇 백엔드 시스템

## 🎯 주요 기능

- **RAG (Retrieval-Augmented Generation)**: PDF 문서 기반 컨텍스트 검색
- **ChatGPT Integration**: GPT-4 기반 자연어 응답 생성
- **Vector Store**: ChromaDB를 사용한 의미론적 검색
- **FastAPI**: 고성능 비동기 REST API
- **Enterprise-grade Logging**: 구조화된 로깅 및 모니터링

## 🏗️ 아키텍처

```
backend/
├── app/
│   ├── api/           # FastAPI 라우트
│   ├── core/          # 설정, 로깅
│   ├── models/        # Pydantic 스키마
│   ├── services/      # 비즈니스 로직
│   │   ├── pdf_processor.py    # PDF 파싱
│   │   ├── vector_store.py     # RAG 시스템
│   │   └── chatbot.py          # ChatGPT 연동
│   └── main.py        # FastAPI 엔트리포인트
├── data/
│   ├── pdfs/          # 원본 PDF 파일
│   └── vector_store/  # ChromaDB 데이터
├── logs/              # 애플리케이션 로그
└── tests/             # 테스트 코드
```

## 🚀 빠른 시작

### 1. 의존성 설치

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env` 파일이 이미 생성되어 있습니다:

```bash
# OpenAI API 키가 설정되어 있습니다
OPENAI_API_KEY=sk-proj-...
OPENAI_MODEL=gpt-4-turbo-preview
```

### 3. 서버 실행

```bash
python -m app.main
```

또는

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

서버가 실행되면:
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/api/v1/health

### 4. 벡터 스토어 초기화

첫 실행 시 PDF 문서를 처리하고 벡터 스토어를 생성합니다:

```bash
curl -X POST http://localhost:8000/api/v1/initialize \
  -H "Content-Type: application/json" \
  -d '{"force_rebuild": false}'
```

## 📡 API 엔드포인트

### Health Check
```bash
GET /api/v1/health
```

### 챗봇 대화
```bash
POST /api/v1/chat
Content-Type: application/json

{
  "query": "출산 지원금에 대해 알려주세요",
  "conversation_history": [],
  "top_k": 5
}
```

### 문서 검색
```bash
POST /api/v1/search
Content-Type: application/json

{
  "query": "양육 지원",
  "top_k": 10,
  "score_threshold": 0.7
}
```

### 통계 조회
```bash
GET /api/v1/stats
```

## 🧪 테스트

### 수동 테스트

1. **Health Check**
```bash
curl http://localhost:8000/api/v1/health
```

2. **초기화**
```bash
curl -X POST http://localhost:8000/api/v1/initialize \
  -H "Content-Type: application/json" \
  -d '{"force_rebuild": true}'
```

3. **채팅 테스트**
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "김해시에서 제공하는 출산 지원 정책을 알려주세요",
    "top_k": 3
  }'
```

4. **검색 테스트**
```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "양육수당",
    "top_k": 5
  }'
```

### 자동화 테스트

```bash
pytest tests/ -v
```

## 🔧 기술 스택

### Core Framework
- **FastAPI 0.109.0**: Modern async web framework
- **Uvicorn**: ASGI server

### RAG Pipeline
- **LangChain 0.1.4**: RAG orchestration
- **ChromaDB 0.4.22**: Vector database
- **OpenAI Embeddings**: text-embedding-3-large
- **PyMuPDF 1.23.21**: PDF processing

### AI/ML
- **OpenAI GPT-4**: Language model
- **OpenAI API 1.10.0**: Python client

### Infrastructure
- **Pydantic 2.5.3**: Data validation
- **Loguru 0.7.2**: Advanced logging
- **python-dotenv**: Environment management

## 📊 성능 최적화

- **비동기 I/O**: FastAPI의 async/await 패턴
- **벡터 검색**: ChromaDB의 고속 ANN 검색
- **응답 캐싱**: 벡터 스토어 영구 저장
- **GZip 압축**: API 응답 압축
- **Connection Pooling**: HTTP 클라이언트 재사용

## 🔒 보안

- **API Key 관리**: 환경변수로 민감정보 분리
- **CORS 설정**: 허용된 오리진만 접근 가능
- **입력 검증**: Pydantic을 통한 엄격한 타입 체크
- **에러 처리**: 민감정보 노출 방지

## 📝 로깅

로그는 `logs/` 디렉토리에 저장됩니다:
- **Console**: 개발 환경에서 컬러 로그
- **File**: 10MB 로테이션, 30일 보관
- **JSON**: 프로덕션 환경에서 구조화된 로그

주요 로그 이벤트:
- 🚀 서버 시작/종료
- 📥 API 요청
- 📤 API 응답 (타이밍 포함)
- 🔍 RAG 검색
- 🤖 LLM API 호출 (토큰 사용량)
- ❌ 에러 및 예외

## 🎨 커스터마이징

### 프롬프트 수정
`app/services/chatbot.py`의 `_build_system_prompt()` 메서드 수정

### 청킹 전략 변경
`.env`에서 설정:
```
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

### LLM 모델 변경
```
OPENAI_MODEL=gpt-4-turbo-preview
```

### 검색 파라미터 조정
```
RETRIEVAL_TOP_K=5
RETRIEVAL_SCORE_THRESHOLD=0.7
```

## 🐛 트러블슈팅

### Vector Store 초기화 실패
```bash
# 기존 스토어 삭제 후 재생성
curl -X POST http://localhost:8000/api/v1/initialize \
  -H "Content-Type: application/json" \
  -d '{"force_rebuild": true}'
```

### OpenAI API 에러
- `.env` 파일의 `OPENAI_API_KEY` 확인
- API 키 유효성 확인
- Rate limit 확인

### PDF 파싱 오류
- PDF 파일이 `data/pdfs/` 디렉토리에 있는지 확인
- PDF 파일 손상 여부 확인

## 📦 배포

### Docker (예정)
```bash
docker build -t eraegaggo-backend .
docker run -p 8000:8000 --env-file .env eraegaggo-backend
```

### Production 설정
`.env` 파일 수정:
```
ENVIRONMENT=production
DEBUG=False
API_RELOAD=False
```

## 📄 라이선스

정부 과제 프로젝트

## 👥 개발자

풀스택 개발자

## 🔗 관련 링크

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/)
