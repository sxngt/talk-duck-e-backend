# 🚀 빠른 시작 가이드

## ⚡ 3분만에 시작하기

### 1️⃣ 의존성 설치 (1분)

```bash
# 가상환경 생성 (선택사항)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt
```

### 2️⃣ 서버 시작 (30초)

```bash
# 방법 1: Python으로 직접 실행
python run.py

# 방법 2: Makefile 사용
make run

# 방법 3: Uvicorn 직접 실행
uvicorn app.main:app --reload
```

서버 실행 확인:
- 🌐 API: http://localhost:8000
- 📚 문서: http://localhost:8000/docs
- 📖 ReDoc: http://localhost:8000/redoc

### 3️⃣ 벡터 스토어 초기화 (1분)

새 터미널에서:

```bash
# 방법 1: Makefile
make init

# 방법 2: curl
curl -X POST http://localhost:8000/api/v1/initialize \
  -H "Content-Type: application/json" \
  -d '{"force_rebuild": true}'
```

### 4️⃣ 첫 질문하기! (10초)

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "김해시 출산 지원금에 대해 알려주세요",
    "top_k": 5
  }'
```

## ✅ 성공 확인

모든 엔드포인트가 정상 작동하는지 확인:

```bash
# Health Check
curl http://localhost:8000/api/v1/health

# Stats
curl http://localhost:8000/api/v1/stats

# Search
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": "양육수당", "top_k": 5}'
```

## 🎯 다음 단계

1. **API 문서 탐색**: http://localhost:8000/docs
2. **상세 예제 확인**: `API_EXAMPLES.md` 참고
3. **코드 구조 이해**: `README.md` 참고

## 🐛 문제 해결

### 포트 충돌
```bash
# 다른 포트로 실행
uvicorn app.main:app --port 8080
```

### 환경변수 오류
```bash
# .env 파일 확인
cat .env

# OpenAI API 키 확인
echo $OPENAI_API_KEY
```

### PDF 파일 없음
```bash
# PDF 파일 위치 확인
ls -l data/pdfs/
```

### 벡터 스토어 초기화 실패
```bash
# 기존 벡터 스토어 삭제
rm -rf data/vector_store/*

# 재초기화
make init
```

## 📞 지원

문제가 있으면 로그를 확인하세요:
```bash
tail -f logs/app.log
```

즐거운 개발 되세요! 🎉
