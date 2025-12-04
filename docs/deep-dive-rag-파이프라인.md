# RAG 파이프라인 - Deep Dive Documentation

**Generated:** 2025-12-04
**Scope:** src/core/
**Files Analyzed:** 1
**Lines of Code:** 592
**Workflow Mode:** Exhaustive Deep-Dive

## Overview

RAG(Retrieval-Augmented Generation) 파이프라인의 핵심 비즈니스 로직을 담고 있는 모듈로, 의도 분석, 검색, 리랭킹, 웹 스크래핑을 통합한 완전한 검색 증강 생성 시스템을 구현합니다.

**Purpose:** 실시간 의도 분석 기반의 지능적인 검색과 2단계 리랭킹을 통한 고품질 컨텍스트 생성
**Key Responsibilities:** 
- 사용자 의도 분석 및 검색 필요성 판단
- 다중 쿼리 생성 및 병렬 검색 실행
- 2단계 리랭킹 (스니펫 + 본문 기반)
- 웹 콘텐츠 스크래핑 및 정제
- DPO 데이터 수집을 통한 모델 개선 지원
**Integration Points:** FastAPI 서버, LLM API 클라이언트, SearXNG 검색 엔진, Jina 리랭커 모델

## Complete File Inventory

### src/core/rag_pipeline.py

**Purpose:** RAG 파이프라인의 핵심 기능을 모듈화한 파일로, 검색, 리랭킹, 스트리밍 지원을 포함한 완전한 RAG 처리 파이프라인을 제공합니다.
**Lines of Code:** 592
**File Type:** Python 모듈

**What Future Contributors Must Know:** 이 파일은 RAG 파이프라인의 핵심이며, 모든 검색, 리랭킹, LLM 상호작용을 처리합니다. 수정 시 성능 영향을 고려해야 하며, 병렬 처리 로직을 유지해야 합니다.

**Exports:**
- `class RAGPipeline` - 완전한 RAG 파이프라인 클래스 (검색, 리랭킹, 스트리밍 지원)
- `def __init__(self, config, logger)` - 초기화 및 설정 로드
- `def initialize_clients(self)` - OpenAI API 클라이언트 초기화
- `def initialize_reranker(self, device)` - 리랭커 모델 초기화
- `async def fetch_url_content(self, url: str) -> str` - URL에서 콘텐츠 추출
- `def run_jina_rerank(self, query: str, documents: List[str], device: str) -> List[Tuple[int, float]]` - Jina 리랭커 실행
- `async def search_and_rerank(self, user_query: str, search_queries: List[str], device: str) -> str` - 전체 검색 및 리랭킹 파이프라인
- `async def analyze_intent_with_8b(self, messages: List[Dict[str, str]]) -> Tuple[bool, str]` - 8B 모델로 의도 분석
- `async def generate_search_queries(self, reasoning: str) -> List[str]` - 검색 쿼리 생성 (DPO 데이터 수집 포함)
- `def construct_system_prompt(self, orig_sys: str, context: str) -> str` - 검색 컨텍스트가 포함된 시스템 프롬프트 구성
- `async def process_chat_completion(self, req, device: str)` - RAG 파이프라인을 통한 전체 채팅 완료 처리

**Dependencies:**
- `re, json, asyncio, httpx, time, uuid` - 표준 라이브러리 (정규식, JSON, 비동기, HTTP, 시간, UUID)
- `typing` - 타입 힌팅 (List, Dict, Optional, Tuple, Any)
- `datetime` - 날짜/시간 처리
- `torch` - PyTorch (GPU 연산, 선택적)
- `transformers` - Hugging Face Transformers (AutoModelForSequenceClassification, AutoTokenizer, 선택적)
- `trafilatura` - 웹 스크래핑 (선택적)
- `openai` - OpenAI API 클라이언트 (AsyncOpenAI)
- `utils.config` - 설정 관리 (ConfigManager)
- `utils.logging` - 구조화된 로깅 (get_logger)

**Used By:**
- `src/api/server.py`

**Key Implementation Details:**

```python
async def search_and_rerank(
    self, user_query: str, search_queries: List[str], device: str
) -> str:
    """Complete search and reranking pipeline."""
    # Step 1: SearXNG search (parallel)
    async with httpx.AsyncClient(timeout=self.search_timeout) as client:
        tasks = []
        for q in search_queries:
            # ... parallel search execution
        responses = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Step 2: First reranking (snippet-based)
    # Step 3: Deep scraping  
    # Step 4: Second reranking (content-based)
    # Step 5: Final context building
```

병렬 처리와 2단계 리랭킹을 통한 효율적인 검색 품질 향상 구현

**Patterns Used:**
- **Async/Await Pattern**: 비동기 I/O를 통한 동시성 처리
- **Pipeline Pattern**: 데이터 처리 단계의 순차적 실행
- **Strategy Pattern**: ML 라이브러리 유무에 따른 그레이스풀 폴백
- **Factory Pattern**: 클라이언트 초기화의 설정 기반 생성

**State Management:** 인스턴스 변수 기반의 상태 관리 (클라이언트, 모델, 설정)

**Side Effects:**
- **External API Calls**: LLM API, SearXNG 검색 엔진 호출
- **File I/O**: DPO 데이터셋 파일에 로그 기록 (append 모드)
- **Network Requests**: 다수 URL에 대한 병렬 웹 스크래핑

**Error Handling:** 그레이스풀 폴백 전략 - ML 라이브러리 부재, 리랭킹 실패, 네트워크 타임아웃 등 각 단계별 예외 처리

**Testing:**
- Test File: (없음 - 개선 필요)
- Coverage: 0%
- Test Approach: (단위/통합 테스트 필요)

**Comments/TODOs:**
- 명시적인 TODO 없음 (안정화된 코드)

---

## Contributor Checklist

- **Risks & Gotchas:** 
  - 모델 로딩 실패 (startup_event)
  - 네트워크 타임아웃 (SearXNG, LLM API)
  - 리랭킹 GPU 메모리 부족
  - DPO 파일 I/O 실패
  - 스트리밍 연결 끊김
  - OpenAI 호환성 깨짐
- **Pre-change Verification Steps:** 
  - 모든 외부 API 엔드포인트 연결 확인
  - Jina 리랭커 모델 로드 테스트
  - 스트리밍 기능 테스트
  - DPO 데이터 파일 쓰기 권한 확인
- **Suggested Tests Before PR:** 
  - 단위 테스트: 각 헬퍼 함수 (analyze_intent_with_8b, generate_search_queries 등)
  - 통합 테스트: 전체 chat_completions 파이프라인
  - 성능 테스트: 타임아웃 및 메모리 사용량
  - 호환성 테스트: OpenAI 클라이언트와의 상호작용

## Architecture & Design Patterns

### Code Organization

- **상단**: 설정 상수 및 글로벌 객체
- **중간**: 헬퍼 함수들 (스크래핑, 리랭킹, 검색, 의도 분석, 쿼리 생성, 프롬프트 구성)
- **하단**: FastAPI 앱 및 메인 엔드포인트
- **하단**: uvicorn 실행 코드

### Design Patterns

- **Async Pipeline**: 단계별 비동기 처리 체인
- **Factory Pattern**: AsyncOpenAI 클라이언트 생성
- **Strategy Pattern**: Positive/Negative 모델 선택 (DPO)
- **Template Method**: 프롬프트 구성 및 응답 포맷팅
- **Observer**: 로깅을 통한 실행 모니터링

### State Management Strategy

글로벌 변수로 공유 리소스 관리:
- LLM 클라이언트 (main, router, negative)
- 리랭커 모델과 토크나이저
- 설정 상수들

### Error Handling Philosophy

- 각 단계별 독립적 에러 처리
- 실패 시 로깅 및 대체 로직 실행
- graceful degradation (예: 검색 실패 시 검색 없이 응답)
- 사용자에게는 깨끗한 에러 메시지

### Testing Strategy

현재 없음. 권장:
- 단위 테스트: 각 함수별 mock 기반 테스트
- 통합 테스트: 전체 API 엔드포인트 테스트
- E2E 테스트: 실제 LLM API와의 상호작용
- 성능 테스트: 동시 요청 및 메모리 사용량

## Data Flow

### Mermaid Flowchart

```mermaid
flowchart TD
    A[사용자 요청<br/>ChatCompletionRequest] --> B[메시지 파싱<br/>최근 대화 추출]
    B --> C[의도 분석<br/>8B 모델]
    C --> D{검색 필요?}

    D -->|Yes| E[검색어 생성<br/>8B Positive + 0.6B Negative]
    D -->|No| I[컨텍스트 없음]

    E --> F[DPO 데이터 수집<br/>JSONL 파일 저장]
    F --> G[SearXNG 다중 쿼리 검색<br/>병렬 HTTP 요청]

    G --> H[중복 제거<br/>스팸 필터링]
    H --> J[1차 리랭킹<br/>Jina 모델, 스니펫 기반]
    J --> K[상위 N개 선택<br/>스크래핑 대상]

    K --> L[본문 스크래핑<br/>Trafilatura, 병렬]
    L --> M[2차 리랭킹<br/>Jina 모델, 본문 기반]
    M --> N[최종 컨텍스트 구성<br/>상위 3개 문서]

    N --> O[시스템 프롬프트 주입<br/>검색 결과 포함]
    I --> O

    O --> P[최종 LLM 호출<br/>8B 모델]
    P --> Q[응답 포맷팅<br/>OpenAI 호환]
    Q --> R{스트리밍?}

    R -->|Yes| S[Server-Sent Events<br/>실시간 스트리밍]
    R -->|No| T[JSON 응답<br/>단일 응답]
    S --> U[클라이언트 응답]
    T --> U
```

### Text Flow Description

```
사용자 요청 (ChatCompletionRequest)
    ↓
메시지 파싱 및 최근 대화 추출
    ↓
[병렬] 의도 분석 (8B 모델) + 검색 필요 판단
    ↓
[조건부] 검색어 생성 (8B Positive + 0.6B Negative 모델) + DPO 데이터 수집
    ↓
[조건부] SearXNG 다중 쿼리 검색 (병렬)
    ↓
중복 제거 및 스팸 필터링
    ↓
1차 리랭킹 (Jina, 스니펫 기반)
    ↓
상위 N개 선택 및 본문 스크래핑 (병렬, Trafilatura)
    ↓
2차 리랭킹 (Jina, 본문 기반)
    ↓
최종 컨텍스트 구성
    ↓
시스템 프롬프트 주입
    ↓
최종 LLM 호출 (8B 모델)
    ↓
응답 포맷팅 (OpenAI 호환) + 스트리밍 처리
    ↓
클라이언트 응답
```

### Data Entry Points

- **HTTP POST /v1/chat/completions**: JSON 요청 바디 (ChatCompletionRequest)

### Data Transformations

- **메시지 추출**: 대화 히스토리 → 최근 메시지 + 시스템 프롬프트
- **의도 분석**: 메시지 히스토리 → 검색 필요 여부 + 추론 텍스트
- **쿼리 생성**: 추론 텍스트 → 3개 검색어 + DPO 데이터
- **검색**: 검색어 → URL+제목+스니펫 리스트
- **1차 리랭킹**: 쿼리+스니펫 → 점수화된 순위
- **스크래핑**: URL → 본문 텍스트
- **2차 리랭킹**: 쿼리+본문 → 최종 점수화된 순위
- **컨텍스트 조립**: 상위 문서 → 구조화된 검색 결과 텍스트
- **프롬프트 주입**: 원본 시스템 프롬프트 + 검색 컨텍스트 → 강화된 시스템 프롬프트
- **LLM 응답**: 강화된 프롬프트 + 사용자 메시지 → 생성된 응답

### Data Exit Points

- **HTTP 200 JSON**: 비스트리밍 응답 (OpenAI ChatCompletionResponse)
- **HTTP 200 SSE**: 스트리밍 응답 (Server-Sent Events)

## Integration Points

### APIs Consumed

- **8B LLM API** (http://127.0.0.1:8000/v1): 의도 분석 및 최종 응답 생성
  - Method: POST /chat/completions
  - Authentication: API 키 "EMPTY"
  - Response: JSON 응답 또는 스트리밍
- **0.6B LLM API** (http://127.0.0.1:8002/v1): 검색어 생성
  - Method: POST /chat/completions
  - Authentication: API 키 "EMPTY"
  - Response: JSON 응답
- **SearXNG API** (http://127.0.0.1:8081/search): 웹 검색
  - Method: GET
  - Authentication: 없음
  - Response: JSON 검색 결과
- **Jina Reranker API**: 로컬 모델 추론
  - Method: 모델 추론
  - Authentication: 없음
  - Response: 리랭킹 점수 리스트

### APIs Exposed

- **POST /v1/chat/completions**: OpenAI 호환 채팅 완료 API
  - Method: POST
  - Request: 
    ```json
    {
      "model": "string",
      "messages": [{"role": "user|assistant|system", "content": "string"}],
      "temperature": 0.2,
      "max_tokens": 1024,
      "stream": false
    }
    ```
  - Response: OpenAI 표준 ChatCompletionResponse

### Shared State

- **main_client**: AsyncOpenAI (8B 모델)
  - Type: AsyncOpenAI
  - Accessed By: analyze_intent_with_8b, chat_completions
- **router_client**: AsyncOpenAI (8B 모델 - 검색어 생성 Positive)
  - Type: AsyncOpenAI
  - Accessed By: generate_search_queries
- **negative_router_client**: AsyncOpenAI (0.6B 네거티브 모델)
  - Type: AsyncOpenAI
  - Accessed By: generate_search_queries
- **rerank_model**: Jina 모델
  - Type: AutoModelForSequenceClassification
  - Accessed By: run_jina_rerank
- **rerank_tokenizer**: Jina 토크나이저
  - Type: AutoTokenizer
  - Accessed By: run_jina_rerank

### Events

- **startup**: FastAPI startup 이벤트 (리랭커 모델 로드)

### Database Access

- **DPO 데이터**: dpo_dataset.jsonl 파일
  - Operations: JSON 라인 추가 (append)
  - Schema: {"timestamp": str, "prompt": str, "chosen": str, "rejected": str}

## Dependency Graph

```
chat_completions (메인 엔드포인트)
├── ChatCompletionRequest (Pydantic validation)
├── analyze_intent_with_8b
│   └── main_client (8B LLM)
├── generate_search_queries
│   ├── router_client (8B LLM - Positive)
│   ├── negative_router_client (0.6B LLM - Negative)
│   └── DPO 파일 I/O
├── search_and_rerank
│   ├── httpx.AsyncClient (SearXNG)
│   ├── run_jina_rerank
│   │   └── rerank_model + rerank_tokenizer (Jina)
│   └── fetch_url_content (trafilatura)
├── construct_system_prompt (string manipulation)
└── main_client (8B LLM for final response)
```

### Entry Points (Not Imported by Others in Scope)

- chat_completions 함수 (FastAPI 엔드포인트)

### Leaf Nodes (Don't Import Others in Scope)

- log_step (로깅 유틸리티)
- construct_system_prompt (문자열 처리)
- ChatCompletionRequest (데이터 모델)

### Circular Dependencies

✓ No circular dependencies detected

## Testing Analysis

### Test Coverage Summary

- **Statements:** 0%
- **Branches:** 0%
- **Functions:** 0%
- **Lines:** 0%

### Test Files

- 없음

### Test Utilities Available

- **FastAPI TestClient**: API 엔드포인트 테스트
- **httpx-mock**: HTTP 요청 모킹
- **pytest-asyncio**: 비동기 테스트 지원
- **torch.mock**: 모델 추론 모킹

### Testing Gaps

- 전체 RAG 파이프라인 통합 테스트 부족
- 외부 API 모킹 및 에러 시뮬레이션 부족
- 스트리밍 응답 테스트 부족
- DPO 데이터 수집 검증 부족
- 메모리/GPU 사용량 테스트 부족

## Related Code & Reuse Opportunities

### Similar Features Elsewhere

- 없음 (이 프로젝트의 핵심 기능)

### Reusable Utilities Available

- **log_step**: 다른 파일에서 로깅 표준화에 재사용 가능
- **fetch_url_content**: 범용 웹 스크래핑 유틸리티
- **run_jina_rerank**: 독립적 리랭킹 서비스로 분리 가능

### Patterns to Follow

- **Async Pipeline Pattern**: 다른 AI 파이프라인 구현 시 참고
- **Multi-Model Integration**: 여러 모델 조합 시 참고
- **OpenAI Compatibility**: API 설계 시 참고

## Implementation Notes

### Code Quality Observations

- 비동기 처리 및 에러 핸들링 잘 구현됨
- 상세한 로깅으로 디버깅 용이
- 모듈화된 함수 구조로 유지보수성 좋음
- OpenAI 호환성 철저히 준수
- 하드웨어 자동 감지 및 최적화 구현

### TODOs and Future Work

- 설정 외부화 (환경 변수 또는 config 파일)
- 테스트 코드 추가
- 성능 모니터링 및 메트릭 수집
- 배치 처리 및 캐싱 구현
- 컨테이너화 및 배포 스크립트

### Known Issues

- 하드코딩된 모델 URL 및 설정
- DPO 파일이 무제한 성장 가능성
- 스트리밍 타임아웃 처리 부족
- 메모리 누수 가능성 (글로벌 모델 객체)

### Optimization Opportunities

- 검색 결과 캐싱 (Redis)
- 모델 응답 캐싱
- 배치 검색어 처리
- GPU 메모리 최적화 (quantization)
- 검색 결과 병렬화 개선

### Technical Debt

- 설정 관리 시스템 부재
- 테스트 코드 완전 부재
- 문서화 부족 (인라인 주석 외)
- 에러 처리 표준화 부족
- 로깅 시스템 개선 필요

## Modification Guidance

### To Add New Functionality

1. 새로운 파이프라인 단계를 추가하려면 chat_completions에 async 단계를 삽입
2. 새로운 모델 통합 시 글로벌 클라이언트 패턴 따르기
3. 새로운 API 파라미터는 ChatCompletionRequest에 Pydantic 필드 추가

### To Modify Existing Functionality

1. OpenAI 호환성 유지 필수
2. 기존 함수 시그니처 변경 시 모든 호출 지점 확인
3. 에러 처리 및 로깅 패턴 유지
4. 성능 영향 평가 (타임아웃, 메모리)

### To Remove/Deprecate

1. 사용하지 않는 함수는 @deprecated 데코레이터 추가 후 제거
2. 하위 호환성 유지하며 점진적 제거
3. 관련 테스트 및 문서 업데이트

### Testing Checklist for Changes

- [ ] OpenAI 클라이언트 호환성 테스트
- [ ] 스트리밍 응답 정상 동작 확인
- [ ] 에러 케이스 graceful handling 확인
- [ ] 메모리 누수 및 GPU 사용량 확인
- [ ] DPO 데이터 파일 정상 쓰기 확인
- [ ] 외부 API 타임아웃 및 재시도 확인
- [ ] 로깅 출력 정상 확인

---

_Generated by `document-project` workflow (deep-dive mode)_
_Base Documentation: docs/index.md_
_Scan Date: 2025-12-04_
_Analysis Mode: Exhaustive_