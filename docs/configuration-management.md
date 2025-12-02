# 설정 관리 분석

## 환경 설정

### 하드코딩된 설정 (rag_proxy_server.py)
- **MAIN_LLM_URL** - http://127.0.0.1:8000/v1
- **ROUTER_LLM_URL** - http://127.0.0.1:8000/v1  
- **ROUTER_LLM_URL_NEGATIVE** - http://127.0.0.1:8002/v1
- **SEARXNG_URL** - http://127.0.0.1:8081/search
- **RERANK_MODEL_NAME** - jinaai/jina-reranker-v2-base-multilingual

### 검색 설정
- MAX_SEARCH_RESULTS_PER_QUERY: 15
- FIRST_RERANK_K: 10
- FINAL_K_CONTEXT: 3
- SEARCH_TIMEOUT: 10.0초

### 모델 설정
- 자동 장치 감지 (CUDA > MPS > CPU)
- float16 정밀도 (GPU 시)
- 평가 모드 실행

## 인증/보안
- 현재 인증 구현 없음
- API 키: "EMPTY" (로컬 개발 환경)
- 스팸 도메인 필터링 구현됨