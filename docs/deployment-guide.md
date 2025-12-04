# 배포 가이드

## 현재 상태
이 프로젝트는 개발 환경용으로 설정되어 있으며, 프로덕션 배포를 위한 설정이 부족합니다.

## 인프라 요구사항
- Python 3.12+ 런타임 환경
- GPU 서버 (CUDA 지원, 권장)
- 최소 8GB RAM (리랭커 모델 로딩용)

## 배포 프로세스

### 1. 환경 변수 설정
현재 설정이 하드코딩되어 있어 환경 변수로 분리 필요:
```bash
export MAIN_LLM_URL="https://your-llm-endpoint.com/v1"
export ROUTER_LLM_URL="https://your-router-endpoint.com/v1"
export SEARXNG_URL="https://your-search-endpoint.com/search"
```

### 2. 컨테이너화 (권장)
```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN pip install uv && uv sync --frozen

COPY . .
EXPOSE 8000

CMD ["uvicorn", "rag_proxy_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 3. 서비스 구성
- **LLM 서비스**: 별도의 VLLM 또는 OpenAI 호환 서버
- **검색 서비스**: SearXNG 인스턴스
- **RAG 프록시**: 이 FastAPI 애플리케이션

## 환경 설정
- **개발**: 로컬 호스트 기반 설정
- **스테이징**: 클라우드 기반 LLM/검색 서비스
- **프로덕션**: 로드 밸런서 + 모니터링 필요

## 보안 고려사항
- API 인증 구현 필요
- 속도 제한 (rate limiting)
- 요청 크기 제한
- 로깅 및 모니터링