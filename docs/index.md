# 프로젝트 문서 인덱스

## 프로젝트 개요

### 프로젝트 정보
- **유형**: Monolith
- **주요 언어**: Python
- **아키텍처**: 서비스/API 중심

## 빠른 참조

### 기술 스택
- Python >=3.12, FastAPI, PyTorch, Transformers, Jina AI, SearXNG, Trafilatura

### 진입점
- **메인 서버**: src/main.py (새로운 구조화된 서버)
- **기존 서버**: rag_proxy_server.py (하위 호환)

### 아키텍처 패턴
- 서비스/API 중심 아키텍처
- 비동기 처리 중심 (asyncio)
- 마이크로서비스 패턴 (LLM 라우팅, 검색, 리랭킹 분리)
- 상태 비저장(stateless) 설계

## 생성된 문서

### 핵심 문서
- [프로젝트 개요](./project-overview.md)
- [아키텍처](./architecture.md)
- [소스 트리 분석](./source-tree-analysis.md)
- [컴포넌트 인벤토리](./component-inventory.md)
- [개발 가이드](./development-guide.md)
- [배포 가이드](./deployment-guide.md)
- [기여 가이드](./contribution-guidelines.md)

### 상세 분석
- [기술 스택](./technology-stack.md)
- [API 계약](./api-contracts-main.md)
- [데이터 모델](./data-models-main.md)
- [설정 관리](./configuration-management.md)
- [종합 분석](./comprehensive-analysis-main.md)

### 프로젝트 관리
- [핵심 폴더 요약](./critical-folders-summary.md)
- [기존 문서 인벤토리](./existing-documentation-inventory.md)

## Deep-Dive Documentation

Detailed exhaustive analysis of specific areas:

- [RAG 파이프라인 Deep-Dive](./deep-dive-rag-파이프라인.md) - RAG 파이프라인 핵심 비즈니스 로직 분석 (1 파일, 592 LOC) - Generated 2025-12-04
- [메인 채팅 완료 API Deep-Dive](./deep-dive-메인-채팅-완료-api.md) - OpenAI 호환 채팅 API 분석 (1 파일, 713 LOC) - Generated 2025-12-04

## 기존 문서

- [README.md](../README.md) - 프로젝트 루트 (빈 파일)

## 시작하기

### 1. 환경 설정
```bash
# Python 버전 확인
python3 --version  # >= 3.12 필요

# uv 설치 (없는 경우)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 개발 환경 자동 설정
./scripts/setup.sh

# 또는 수동으로 의존성 설치
uv sync
```

### 2. 외부 서비스 설정
- **LLM 서버**: http://127.0.0.1:8000/v1 (Qwen3-8B-AWQ)
- **네거티브 LLM**: http://127.0.0.1:8002/v1 (Qwen3-0.6B-GGUF)
- **검색 엔진**: http://127.0.0.1:8081 (SearXNG)

### 3. 서버 시작
```bash
# 새로운 구조화된 서버 시작
uv run python src/main.py

# 기존 RAG 프록시 서버 (하위 호환)
python rag_proxy_server.py

# 또는 전체 시스템 시작
./run_all.sh
```

### 4. API 테스트
```bash
curl -X POST "http://localhost:8000/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{"model": "test", "messages": [{"role": "user", "content": "Hello"}]}'
```

## 주요 기능

### 🔥 핵심 기능
- **실시간 의도 분석** - 8B 모델 기반
- **다중 쿼리 검색** - SearXNG 연동
- **2단계 리랭킹** - 스니펫 + 본문 기반
- **스트리밍 응답** - 실시간 응답 지원
- **DPO 데이터 수집** - 모델 개선용

### 🛠️ 기술적 특징
- **OpenAI API 호환** - 기존 클라이언트와 호환
- **비동기 처리** - 높은 동시성 지원
- **자동 장치 감지** - CUDA > MPS > CPU
- **스팸 필터링** - 품질 높은 검색 결과

## 개발 참고사항

### ⚠️ 현재 제한사항
- 기존 rag_proxy_server.py는 하드코딩된 설정 사용
- 인증/보안 구현 없음
- 자동화된 테스트 부재
- 프로덕션 배포 설정 부족

### ✅ Epic 1 개선 완료
- ✅ 환경 변수 기반 설정 관리 (ConfigManager)
- ✅ 구조화된 로깅 시스템 (structlog)
- ✅ 표준화된 프로젝트 구조 (src/, config/, data/ 등)
- ✅ 자동화된 개발 환경 설정 (scripts/setup.sh)
- ✅ uv 기반 의존성 관리

### 🚀 다음 개선 방향
- API 인증 및 속도 제한
- 단위/통합 테스트 추가
- 컨테이너화 및 배포 자동화
- 모니터링 및 메트릭 수집

---

👆 **이 인덱스가 AI 지원 개발을 위한 주요 진입점입니다.**

새로운 기능을 계획할 때 이 문서들을 참고하여 기존 아키텍처와 통합하세요.

---

## 📋 Epic 1 완료 상태

**Epic 1: 프로젝트 기반 설정 및 인프라 구축**이 완료되었습니다!

### ✅ 완료된 작업
- [x] 프로젝트 구조 표준화 (src/, config/, data/, models/, results/, logs/)
- [x] 설정 관리 시스템 (ConfigManager with YAML)
- [x] 구조화된 로깅 (structlog with JSON output)
- [x] 개발 환경 자동화 (scripts/setup.sh)
- [x] uv 기반 의존성 관리 (pyproject.toml 업데이트)

### 🎯 새로운 진입점
```bash
# Epic 1 기반으로 시작
./scripts/setup.sh
uv run python src/main.py

# API 문서: http://localhost:8000/docs
# Health check: http://localhost:8000/health
```

### 📚 기술 사양
- [Epic 1 기술 사양](./sprint-artifacts/tech-spec-epic1-infrastructure.md)