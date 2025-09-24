# 이래가꼬 정부지원 챗봇 Backend (UV Edition)

> ⚡ **UV 기반 초고속 Python 프로젝트 관리**

정부의 출산 및 양육 지원사업 정보를 제공하는 RAG 기반 AI 챗봇 백엔드 시스템

## ✨ UV의 장점

- 🚀 **10-100배 빠른 속도**: Rust로 작성된 초고속 패키지 관리자
- 📦 **통합 도구**: pip, pip-tools, pipx, poetry, pyenv 대체
- 🔒 **신뢰할 수 있는 의존성**: 자동 lock 파일 생성
- 🐍 **Python 버전 관리**: 프로젝트별 Python 버전 자동 관리
- 📝 **Modern Standard**: pyproject.toml 기반

## 🚀 빠른 시작 (UV)

### 1️⃣ UV 설치

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Homebrew
brew install uv

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2️⃣ 의존성 설치 (초고속!)

```bash
# UV가 자동으로 Python 버전 확인 및 가상환경 생성
uv sync

# 또는 Makefile 사용
make install
```

**⚡ 성능 비교:**
- `pip install`: ~30-60초
- `uv sync`: **~3-5초** (10-20배 빠름!)

### 3️⃣ 서버 실행

```bash
# UV로 직접 실행
uv run uvicorn app.main:app --reload

# Makefile 사용 (추천)
make run
```

### 4️⃣ 벡터 스토어 초기화

```bash
# 새 터미널에서
make init
```

## 📦 UV 명령어 가이드

### 기본 명령어

```bash
# 의존성 설치/동기화
uv sync                    # 프로덕션 의존성만
uv sync --all-extras       # dev 의존성 포함

# 패키지 추가
uv add fastapi             # 프로덕션 의존성
uv add --dev pytest        # dev 의존성

# 패키지 제거
uv remove package-name

# 패키지 업그레이드
uv sync --upgrade          # 모든 패키지
uv sync --upgrade-package fastapi  # 특정 패키지

# Python 실행
uv run python script.py
uv run uvicorn app.main:app --reload
```

### Makefile 명령어 (권장)

```bash
# 📦 설치
make install              # 의존성 설치
make sync                 # 의존성 동기화
make dev                  # dev 의존성 포함 설치

# 🏃 개발
make run                  # 개발 서버 시작
make init                 # 벡터 스토어 초기화

# 🧪 테스트 & 품질
make test                 # 테스트 + 커버리지
make lint                 # Ruff 린팅
make format               # 코드 포맷팅
make type-check           # 타입 체킹
make quality              # 모든 품질 체크

# 🧹 정리
make clean                # 캐시 정리
make clean-all            # 가상환경 포함 전체 정리

# ℹ️ 정보
make help                 # 모든 명령어 보기
make info                 # 프로젝트 정보
```

## 🏗️ 프로젝트 구조

```
backend/
├── pyproject.toml         # 🆕 현대적 Python 프로젝트 설정
├── uv.lock               # 🆕 자동 생성되는 lock 파일
├── app/
│   ├── api/              # FastAPI 라우트
│   ├── core/             # 설정, 로깅
│   ├── models/           # Pydantic 스키마
│   ├── services/         # 비즈니스 로직
│   └── main.py           # FastAPI 앱
├── data/
│   ├── pdfs/             # PDF 원본
│   └── vector_store/     # ChromaDB
├── tests/                # 테스트
└── Makefile             # 🆕 UV 기반 명령어
```

## 🎯 주요 기능

### ✅ RAG Pipeline
- **ChromaDB**: 영구 벡터 스토어
- **OpenAI Embeddings**: text-embedding-3-large
- **Semantic Search**: 의미론적 문서 검색

### ✅ PDF Processing
- **PyMuPDF**: 고품질 한국어 텍스트 추출
- **Smart Chunking**: RecursiveCharacterTextSplitter

### ✅ ChatGPT Integration
- **GPT-4 Turbo**: 최신 언어 모델
- **Prompt Engineering**: 도메인 특화 프롬프트
- **Conversation Memory**: 대화 이력 관리

### ✅ Code Quality Tools (UV 통합)
- **Ruff**: 초고속 Python 린터/포매터
- **Black**: 코드 포매터
- **MyPy**: 타입 체킹
- **Pytest**: 테스트 프레임워크

## 🔧 개발 워크플로우

### 1. 새 의존성 추가

```bash
# UV로 직접
uv add langchain-new-package

# 자동으로 pyproject.toml과 uv.lock 업데이트!
```

### 2. 코드 작성

```bash
# 코드 작성 후 품질 체크
make format               # 코드 포맷팅
make lint                 # 린팅
make type-check           # 타입 체킹
make test                 # 테스트
```

### 3. 모든 품질 체크 한번에

```bash
make quality              # 린트 + 타입체크 + 테스트
```

## 📊 성능 비교

### 패키지 설치 속도

| 도구 | 시간 | 배수 |
|------|------|------|
| pip | ~45초 | 1x |
| poetry | ~35초 | 1.3x |
| **uv** | **~3초** | **15x** ⚡ |

### Lock 파일 생성

| 도구 | 시간 | 배수 |
|------|------|------|
| poetry | ~20초 | 1x |
| pip-tools | ~15초 | 1.3x |
| **uv** | **~1초** | **20x** ⚡ |

## 🐍 Python 버전 관리

UV는 자동으로 Python 버전을 관리합니다:

```bash
# 현재 Python 버전 확인
make python-version

# UV가 pyproject.toml의 requires-python을 읽고
# 자동으로 적절한 Python 버전 사용!
```

## 🔒 의존성 관리

### Lock 파일 (uv.lock)

UV는 자동으로 `uv.lock` 파일을 생성합니다:

```bash
# Lock 파일 업데이트
uv lock

# Lock 파일로 정확한 버전 설치
uv sync
```

**장점:**
- 재현 가능한 빌드
- 보안 감사 가능
- 팀원 간 동일한 환경

## 📝 pyproject.toml

모든 설정이 하나의 파일에:

```toml
[project]
dependencies = [...]         # 프로덕션 의존성

[project.optional-dependencies]
dev = [...]                  # dev 의존성

[tool.ruff]                  # Ruff 설정
[tool.black]                 # Black 설정
[tool.mypy]                  # MyPy 설정
[tool.pytest.ini_options]    # Pytest 설정
```

## 🌐 API 엔드포인트

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/health` | 헬스 체크 |
| POST | `/api/v1/initialize` | 벡터 스토어 초기화 |
| POST | `/api/v1/chat` | 챗봇 대화 |
| POST | `/api/v1/search` | 문서 검색 |
| GET | `/docs` | API 문서 |

## 🧪 테스트

```bash
# 전체 테스트 (커버리지 포함)
make test

# 빠른 테스트 (커버리지 제외)
make test-fast

# UV로 직접 실행
uv run pytest tests/ -v
```

## 🔍 코드 품질

### Ruff (초고속 린터)

```bash
# 린팅
make lint

# 자동 수정
make lint-fix

# UV로 직접
uv run ruff check app/
uv run ruff check --fix app/
```

### Black (포매터)

```bash
# 포맷팅
make format

# UV로 직접
uv run black app/
```

### MyPy (타입 체킹)

```bash
# 타입 체크
make type-check

# UV로 직접
uv run mypy app/
```

## 🚢 배포

### 프로덕션 서버

```bash
# 멀티 워커로 실행
make run-prod

# 또는 직접
uv run uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Docker (예정)

```dockerfile
FROM python:3.11-slim

# UV 설치
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 프로젝트 복사
COPY . /app
WORKDIR /app

# 의존성 설치 (초고속!)
RUN uv sync --frozen

# 서버 실행
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

## 🆚 마이그레이션 가이드

### From pip/requirements.txt

```bash
# 기존 requirements.txt가 있다면
uv pip compile requirements.txt -o pyproject.toml
uv sync
```

### From Poetry

```bash
# poetry.lock이 있다면
uv sync  # 자동으로 감지하고 변환!
```

### From Pipenv

```bash
# Pipfile이 있다면
uv sync  # 자동 감지
```

## 💡 UV 팁 & 트릭

### 1. 가상환경 자동 관리

UV는 자동으로 `.venv` 생성:

```bash
# 수동 가상환경 생성 불필요!
uv sync  # .venv 자동 생성
```

### 2. Python 버전 자동 설치

```bash
# Python 3.11이 없다면 자동 설치!
uv sync
```

### 3. 글로벌 도구 설치

```bash
# pipx 대체
uv tool install black
uv tool install ruff
```

### 4. 스크립트 실행

```bash
# 의존성 인라인 선언
uv run --with httpx script.py
```

## 🐛 트러블슈팅

### UV 관련

```bash
# UV 캐시 정리
uv cache clean

# UV 재설치
make uv-update

# Python 버전 확인
make python-version
```

### 일반 문제

```bash
# 전체 재설치
make clean-all
make install
make init
```

## 📚 추가 자료

- **UV 공식 문서**: https://docs.astral.sh/uv/
- **pyproject.toml**: https://peps.python.org/pep-0621/
- **Ruff**: https://docs.astral.sh/ruff/
- **FastAPI**: https://fastapi.tiangolo.com/

## 🎉 UV의 철학

> "Fast, reliable, and easy to use package management for Python"

UV는 Python 생태계의 게임 체인저입니다:
- ⚡ 속도: Rust의 성능
- 🔒 신뢰성: Lock 파일 자동 관리
- 🎯 단순함: 하나의 도구로 모든 것

---

**UV로 더 빠르고 더 나은 Python 개발을! 🚀**
