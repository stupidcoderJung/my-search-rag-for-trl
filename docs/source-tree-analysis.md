# 소스 트리 분석

## 프로젝트 구조

```
serving_exam/                          # 프로젝트 루트
├── .bmad/                            # BMad 워크플로우 시스템
│   ├── bmb/                          # BMad Builder 모듈
│   ├── bmm/                          # BMad Main 모듈
│   ├── cis/                          # Creative Innovation Suite
│   └── core/                         # 핵심 워크플로우 엔진
├── docs/                             # 생성된 문서들
│   ├── project-scan-report.json       # 워크플로우 상태
│   ├── existing-documentation-inventory.md
│   ├── technology-stack.md
│   ├── api-contracts-main.md
│   ├── data-models-main.md
│   ├── configuration-management.md
│   └── comprehensive-analysis-main.md
├── .python-version                   # Python 버전 명시
├── README.md                         # 프로젝트 설명 (현재 빈 파일)
├── pyproject.toml                    # Python 프로젝트 설정
├── main.py                           # 간단한 메인 함수
├── rag_proxy_server.py               # 🔥 핵심 RAG 서버 (638라인)
├── dpo_dataset.jsonl                 # DPO 훈련 데이터
├── llama_router.log                  # 라우터 로그
├── rag_proxy.log                     # 프록시 로그
├── vllm.log                          # VLLM 로그
├── nohup.out                         # 백그라운드 실행 로그
├── run_all.sh                        # 전체 실행 스크립트
└── uv.lock                           # 의존성 잠금 파일
```

## 핵심 파일 설명

### 🚀 rag_proxy_server.py
- **목적**: RAG(Retrieval-Augmented Generation) 프록시 서버
- **주요 기능**:
  - FastAPI 기반 웹 서버
  - 의도 분석 (8B 모델)
  - 검색 쿼리 생성 (0.6B 모델)
  - SearXNG 검색 엔진 연동
  - Jina AI 리랭킹 (2단계)
  - 웹 콘텐츠 스크래핑
  - 스트리밍 응답 지원

### ⚙️ pyproject.toml
- **목적**: Python 프로젝트 설정 및 의존성 관리
- **주요 의존성**: trafilatura (웹 스크래핑)

### 📊 로그 파일들
- **llama_router.log**: LLM 라우팅 로그
- **rag_proxy.log**: RAG 프록시 동작 로그
- **vllm.log**: VLLM 모델 서버 로그

## 진입점
- **메인 서버**: `rag_proxy_server.py` (FastAPI, 포트 8000)
- **간단한 테스트**: `main.py` (Hello World 출력)

## 중요 디렉토리
- **docs/**: 이 문서화 프로젝트의 모든 출력물
- **.bmad/**: BMad 워크플로우 및 에이전트 시스템 (프로젝트 관리용)