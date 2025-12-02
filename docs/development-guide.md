# 개발 안내서

## 사전 요구사항
- Python >= 3.12
- CUDA 지원 GPU (권장) 또는 Apple Silicon MPS
- Docker (선택사항)

## 설치 단계

### 1. 환경 설정
```bash
# Python 버전 확인
python --version  # >= 3.12 필요

# 가상환경 생성 (권장)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는 venv\Scripts\activate  # Windows
```

### 2. 의존성 설치
```bash
# uv 사용 (권장)
uv sync

# 또는 pip 사용
pip install -e .
```

### 3. 외부 서비스 설정
- **LLM 서버**: http://127.0.0.1:8000/v1 (Qwen3-8B-AWQ)
- **네거티브 LLM**: http://127.0.0.1:8002/v1 (Qwen3-0.6B-GGUF)
- **검색 엔진**: http://127.0.0.1:8081 (SearXNG)

## 실행 명령어

### 개발 모드
```bash
# RAG 프록시 서버 시작
python rag_proxy_server.py

# 또는 uvicorn 직접 사용
uvicorn rag_proxy_server:app --host 0.0.0.0 --port 8000 --reload
```

### 전체 시스템 시작
```bash
# 제공된 스크립트 사용
./run_all.sh
```

## 테스트
- 현재 별도의 테스트 파일 없음
- API 엔드포인트 테스트:
```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{"model": "test", "messages": [{"role": "user", "content": "Hello"}]}'
```

## 일반적인 개발 작업
1. **새로운 리랭커 모델 추가**: rag_proxy_server.py의 RERANK_MODEL_NAME 수정
2. **검색 파라미터 조정**: FIRST_RERANK_K, FINAL_K_CONTEXT 상수 수정
3. **새 LLM 엔드포인트 추가**: URL 상수 및 클라이언트 설정 수정