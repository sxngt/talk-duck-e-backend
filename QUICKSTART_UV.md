# ⚡ 이래가꼬 Backend - UV 빠른 시작

> **1분만에 시작하기** - UV의 초고속 성능을 체험하세요!

## 🚀 초고속 시작 (3단계)

### 1️⃣ 의존성 설치 (3-5초!)

```bash
uv sync
```

**이게 끝입니다!** UV가 자동으로:
- ✅ Python 버전 확인
- ✅ 가상환경 생성 (`.venv`)
- ✅ 모든 의존성 설치
- ✅ Lock 파일 생성 (`uv.lock`)

### 2️⃣ 서버 시작 (1초)

```bash
make run
```

또는

```bash
uv run uvicorn app.main:app --reload
```

### 3️⃣ 벡터 스토어 초기화 (30초)

**새 터미널**에서:

```bash
make init
```

## ✅ 동작 확인

### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

### 첫 질문!
```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "김해시 출산 지원금"}'
```

### API 문서
브라우저에서: http://localhost:8000/docs

## 📦 UV 핵심 명령어

```bash
# 설치
uv sync                    # 프로덕션 의존성
uv sync --all-extras       # dev 포함

# 실행
uv run python script.py    # 스크립트 실행
uv run uvicorn ...         # 서버 실행

# 패키지 관리
uv add package             # 추가
uv remove package          # 제거
uv sync --upgrade          # 업그레이드
```

## 🎯 Makefile 치트시트

```bash
make help                  # 모든 명령어 보기

# 개발
make run                   # 서버 시작
make init                  # 벡터 스토어 초기화

# 품질
make test                  # 테스트
make lint                  # 린팅
make format                # 포맷팅
make quality               # 모든 체크

# 정리
make clean                 # 캐시 정리
```

## ⚡ 속도 체험

### 설치 속도 비교

```bash
# pip (기존)
time pip install -r requirements.txt
# 결과: ~45초

# uv (새로운)
time uv sync
# 결과: ~3초 ⚡ (15배 빠름!)
```

### 실행 속도

```bash
# 기존
source venv/bin/activate
python -m uvicorn app.main:app --reload

# UV
uv run uvicorn app.main:app --reload
# 가상환경 활성화 불필요!
```

## 🐍 Python 버전

UV가 자동으로 관리:

```bash
# 현재 버전 확인
uv run python --version

# pyproject.toml의 requires-python을 따름
# Python 3.11+ 권장
```

## 🔧 개발 워크플로우

### 1. 코드 변경
```bash
# 에디터에서 코드 수정
```

### 2. 품질 체크
```bash
make format                # 포맷팅
make lint                  # 린팅
make test                  # 테스트
```

### 3. 새 패키지 추가
```bash
uv add langchain-new-package
# 자동으로 pyproject.toml과 uv.lock 업데이트!
```

## 🆕 pip/poetry에서 마이그레이션

### From pip
```bash
# requirements.txt가 있다면
uv sync  # 자동으로 변환!
```

### From poetry
```bash
# poetry.lock이 있다면
uv sync  # 자동 감지!
```

## 🐛 문제 해결

### UV 캐시 문제
```bash
uv cache clean
uv sync
```

### 완전 재설치
```bash
make clean-all
make install
```

### 포트 충돌
```bash
uv run uvicorn app.main:app --port 8080
```

## 💡 UV 꿀팁

### 1. 인라인 의존성
```bash
# 스크립트에 필요한 패키지 임시 설치
uv run --with httpx python script.py
```

### 2. 글로벌 도구
```bash
# pipx 대체
uv tool install ruff
uv tool install black
```

### 3. 다른 Python 버전 테스트
```bash
uv run --python 3.12 pytest
```

## 📊 프로젝트 상태 확인

```bash
# 프로젝트 정보
make info

# UV 버전
uv --version

# Python 버전
uv run python --version

# 설치된 패키지
uv pip list
```

## 🎯 다음 단계

1. **API 탐색**: http://localhost:8000/docs
2. **전체 문서**: `README_UV.md` 읽기
3. **API 예제**: `API_EXAMPLES.md` 참고

## 🌟 UV의 장점

- ⚡ **10-100배 빠른 속도**
- 🔒 **자동 Lock 파일**
- 🐍 **Python 버전 자동 관리**
- 📦 **하나의 도구로 모든 것**
- 🎯 **Zero Configuration**

---

**UV로 Python 개발을 날개를 달자! 🚀**

문제가 있으면: `make help`
