# 기술 스택 분석

## 기술 스택 테이블

| 카테고리 | 기술 | 버전 | 근거 |
|---------|------|------|------|
| 언어 | Python | >=3.12 | pyproject.toml에 명시됨 |
| 웹 프레임워크 | FastAPI | 최신 | rag_proxy_server.py에서 import |
| LLM 클라이언트 | OpenAI | 최신 | AsyncOpenAI 사용 |
| 머신러닝 | PyTorch | 최신 | GPU/CPU 지원 코드 |
| 텍스트 처리 | Transformers | 최신 | Jina 리랭커 모델 로드 |
| 웹 스크래핑 | Trafilatura | >=2.0.0 | pyproject.toml 의존성 |
| HTTP 클라이언트 | httpx | 최신 | 비동기 HTTP 요청 |
| 데이터 모델링 | Pydantic | 최신 | FastAPI와 함께 사용 |

## 아키텍처 패턴

**서비스/API 중심 아키텍처**
- FastAPI 기반의 REST API 서버
- 비동기 처리 중심 (asyncio)
- 마이크로서비스 패턴 (LLM 라우팅, 검색, 리랭킹 분리)
- 상태 비저장(stateless) 설계